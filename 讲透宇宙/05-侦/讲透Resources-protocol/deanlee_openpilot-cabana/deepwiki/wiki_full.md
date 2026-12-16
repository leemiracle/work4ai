# Page: Cabana Overview

# Cabana Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [assets/activity.svg](assets/activity.svg)
- [assets/circle-alert.svg](assets/circle-alert.svg)
- [assets/history.svg](assets/history.svg)
- [assets/list-tree.svg](assets/list-tree.svg)
- [assets/maximize-2.svg](assets/maximize-2.svg)
- [assets/video-off.svg](assets/video-off.svg)
- [resources.qrc](resources.qrc)
- [src/main.cc](src/main.cc)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)
- [src/modules/streams/stream_selector.cc](src/modules/streams/stream_selector.cc)

</details>



Cabana is a high-performance CAN / CAN FD bus analysis and visualization tool [README.md:3-5](). Originally developed for the **openpilot** ecosystem, it serves as a standalone general-purpose analyzer for decoding vehicle network signals, reverse-engineering unknown messages, and replaying recorded drives with synchronized video [README.md:7-9]().

### Key Capabilities

Cabana provides a suite of tools designed for rapid signal identification and validation:
*   **Live Bit Heatmap**: Visualizes bit flips in real-time with decay effects to highlight active data [README.md:13-13]().
*   **Pattern Analysis**: Automatically categorizes and colors bytes based on trends (Increasing, Decreasing, Toggling, or Noisy) [README.md:14-14]().
*   **Reverse Engineering Tools**: Built-in dialogs for finding similar bit patterns across the bus or searching for signals matching specific value ranges [README.md:15-16]().
*   **Synchronized Playback**: Replays CAN logs in lock-step with multi-camera video streams (Road, Wide, and Driver cameras) [README.md:20-20](), [src/main.cc:61-63]().
*   **DBC Management**: A full-featured editor for Database CAN (DBC) files, including undo/redo support and automatic car fingerprint matching [README.md:23-23](), [src/modules/dbc/dbc_controller.cc:78-85]().

### Supported Data Sources

Cabana supports a wide variety of input streams, ranging from local log files to live hardware interfaces:

| Source Type | Implementation Class | Description |
| :--- | :--- | :--- |
| **Openpilot Route** | `ReplayStream` | Local or remote openpilot drive replays [src/main.cc:35-36](). |
| **Log Files** | `AbstractStream` | Supports Vector `.asc`, `candump` `.log`, and PEAK `.trc` formats [README.md:27-32](). |
| **SocketCAN** | `SocketCanStream` | Live capture from Linux SocketCAN interfaces (e.g., `can0`) [src/main.cc:25-25](). |
| **Panda** | `PandaStream` | Live capture via USB-connected comma.ai Panda hardware [src/main.cc:16-18](). |
| **Network** | `DeviceStream` | Live streaming over ZMQ/Msgq from a remote device [src/main.cc:14-14](). |

For details on how to configure these sources, see [Connecting a Data Source](#1.2).

### System Architecture

The application is built on the Qt6 framework and follows a modular architecture coordinated by the `MainWindow` [src/mainwin.cc:29-33]().

#### High-Level Component Relationship
The following diagram illustrates how the major UI modules interact with the underlying data streams and DBC management logic.

**System Component Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface"]
        Data["CAN Data Stream"]
        Logic["DBC Logic"]
    end

    subgraph "Code Entity Space"
        MW["MainWindow"]
        SM["StreamManager"]
        DM["dbc::Manager"]
        DC["DbcController"]
        AS["AbstractStream"]
        
        MW --> SM
        MW --> DC
        DC --> DM
        SM --> AS
        
        subgraph "UI Panels"
            ML["MessageList"]
            MI["MessageInspector"]
            CP["ChartsPanel"]
            VP["VideoPlayer"]
        end
        
        MW --> ML
        MW --> MI
        MW --> CP
        MW --> VP
    end

    UI --- MW
    Data --- AS
    Logic --- DC
```
Sources: [src/mainwin.h:64-72](), [src/mainwin.cc:55-70](), [src/modules/dbc/dbc_controller.h:14-48]()

#### Application Lifecycle
1.  **Initialization**: `main.cc` parses command line arguments and creates the appropriate `AbstractStream` [src/main.cc:77-79]().
2.  **Coordination**: `MainWindow` initializes the core UI panels (`MessageList`, `MessageInspector`, `ChartsPanel`, `VideoPlayer`) and the `DbcController` [src/mainwin.cc:29-37]().
3.  **Data Flow**: The `SystemRelay` and `StreamManager` singletons broadcast CAN events and status updates to the UI components [src/mainwin.cc:55-66]().
4.  **DBC Interaction**: User edits are managed by `DbcController`, which interfaces with the `dbc::Manager` to update signal definitions and notify the UI of changes [src/modules/dbc/dbc_controller.cc:31-34]().

### Getting Started
To begin using Cabana, you must first install the required system dependencies (such as Qt6, FFmpeg, and ZMQ) and build the project using the SCons build system.

For details, see [Getting Started: Installation and Build](#1.1).

Sources: [src/main.cc:41-85](), [src/mainwin.cc:1-53](), [README.md:1-36](), [src/modules/dbc/dbc_controller.cc:1-29]()

---

# Page: Getting Started: Installation and Build

# Getting Started: Installation and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [SConstruct](SConstruct)
- [assets/activity.svg](assets/activity.svg)
- [assets/circle-alert.svg](assets/circle-alert.svg)
- [assets/history.svg](assets/history.svg)
- [assets/list-tree.svg](assets/list-tree.svg)
- [assets/maximize-2.svg](assets/maximize-2.svg)
- [assets/video-off.svg](assets/video-off.svg)
- [resources.qrc](resources.qrc)
- [src/SConscript](src/SConscript)
- [src/core/streams/device_stream.h](src/core/streams/device_stream.h)
- [src/main.cc](src/main.cc)
- [src/modules/settings/settings.cc](src/modules/settings/settings.cc)
- [src/modules/settings/settings.h](src/modules/settings/settings.h)
- [src/modules/streams/stream_selector.cc](src/modules/streams/stream_selector.cc)

</details>



This page provides a technical guide for setting up the Cabana development environment, configuring the SCons build system, and executing the application with various streaming and replay options. Cabana is a cross-platform CAN bus analyzer built on Qt6, utilizing a high-performance C++ backend for real-time signal processing and visualization.

## Prerequisites

Cabana requires several system-level libraries for networking (ZMQ), serialization (Cap'n Proto), media decoding (FFmpeg), and graphics (Qt6, OpenCL).

### System Dependencies (Ubuntu/Debian)
The following packages are required for a successful build on Debian-based systems:
*   **Compilers:** `g++`, `clang`
*   **Serialization/IPC:** `capnproto`, `libcapnp-dev`, `libzmq3-dev`
*   **Media/Compression:** `libavcodec-dev`, `libavformat-dev`, `libavutil-dev`, `libswscale-dev`, `libbz2-dev`, `libzstd-dev`
*   **Graphics/UI:** `qt6-base-dev`, `qt6-tools-dev`, `libqt6charts6-dev`, `libqt6svg6-dev`, `libqt6serialbus6-dev`, `libqt6opengl6-dev`, `libgles2-mesa-dev`, `opencl-headers`, `ocl-icd-opencl-dev`
*   **Hardware Access:** `libusb-1.0-0-dev`

Sources: [README.md:49-55](), [.github/workflows/release.yml:34-73]()

### Python Environment
Cabana uses SCons as its build orchestrator and requires specific Python packages for code generation (Cython) and message parsing (pycapnp).
```bash
python3 -m pip install --upgrade pip
python -m pip install --no-cache-dir scons numpy "cython>=3.0" setuptools pycapnp
```
Sources: [README.md:67-72](), [.github/workflows/release.yml:75-78]()

---

## Build System Configuration

Cabana uses a tiered SCons configuration. The top-level `SConstruct` handles platform detection and global compiler flags, while `src/SConscript` manages the Qt6 specific build pipeline (MOC, UIC, RCC).

### Platform Detection and Flags
The build system supports `x86_64`, `aarch64` (Linux PC), `larch64` (comma three/TICI), and `Darwin` (macOS arm64).
*   **C++ Standard:** The project targets C++20 `[-std=c++20]`.
*   **Optimization:** Defaulted to `-O2` with `-fPIC`.
*   **macOS (Darwin):** Automatically locates Qt6 via `brew --prefix`.

Sources: [SConstruct:29-40](), [SConstruct:62](), [src/SConscript:20-28]()

### Qt6 Build Pipeline
The `src/SConscript` file extends SCons to handle Qt's meta-object system and resource compilation.

**Qt Build Process Flow**
The diagram below illustrates how source files are processed by the Qt tools before being linked into the final `cabana` binary.

| Tool | Code Entity | Description |
| :--- | :--- | :--- |
| `moc` | `QT_MOC` | Generates meta-object code for classes with `Q_OBJECT` macro. |
| `uic` | `QT_UIC` | Converts `.ui` XML files into C++ headers. |
| `rcc` | `RCC` | Compiles `resources.qrc` and assets (SVGs) into `assets.cc`. |

**Qt Resource Data Flow**
```mermaid
graph TD
    subgraph "Resource Compilation"
        A["resources.qrc"] -->|"$RCC"| B["#build/assets/assets.cc"]
        C["assets/*.svg"] -->|Dependency| B
    end

    subgraph "Object Linking"
        D["src/*.cc"] --> E["#build/cabana_lib"]
        F["src/*/*.cc"] --> E
        B --> G["#cabana binary"]
        E --> G
        H["main.cc"] --> G
    end

    subgraph "External Libraries"
        I["Qt6::Widgets"] -.-> G
        J["FFmpeg (avcodec)"] -.-> G
        K["ZMQ"] -.-> G
    end
```
Sources: [src/SConscript:61-75](), [src/SConscript:98-101](), [src/SConscript:103-114]()

---

## Command-Line Interface and Initialization

The entry point is `src/main.cc`, which initializes the `QApplication`, sets the visual theme, and parses command-line arguments to instantiate the appropriate `AbstractStream`.

### Stream Creation Logic
The `createStream` function determines the data source based on the provided CLI flags.

| Flag | Stream Class | Description |
| :--- | :--- | :--- |
| `--zmq <ip>` | `DeviceStream` | Connects to a remote comma device via ZMQ. |
| `--msgq` | `DeviceStream` | Reads from local msgq (internal device use). |
| `--panda` | `PandaStream` | Connects to a USB-attached Panda. |
| `--socketcan` | `SocketCanStream` | Attaches to a Linux SocketCAN interface. |
| `route` | `ReplayStream` | Loads a recorded openpilot route. |

Sources: [src/main.cc:13-39](), [src/main.cc:55-71]()

### Command-Line Entities
```mermaid
graph LR
    subgraph "CLI Entry Point"
        MAIN["main()"] --> PARSE["QCommandLineParser::process()"]
    end

    subgraph "Stream Factory"
        PARSE --> CS["createStream()"]
        CS --> DS["DeviceStream"]
        CS --> PS["PandaStream"]
        CS --> SCS["SocketCanStream"]
        CS --> RS["ReplayStream"]
    end

    subgraph "Application UI"
        DS --> MW["MainWindow"]
        PS --> MW
        SCS --> MW
        RS --> MW
    end

    style MAIN stroke-width:2px
    style CS stroke-width:2px
```
Sources: [src/main.cc:41-85](), [src/main.cc:13-39]()

---

## Execution and Runtime Options

Once built, the `cabana` binary can be executed with various options to control the environment and data input.

### Common Execution Examples
*   **Demo Mode:** `./cabana --demo` - Runs a pre-defined route for testing UI features.
*   **Live ZMQ Stream:** `./cabana --zmq 192.168.1.10` - Connects to a device at the specified IP.
*   **Video Control:** `./cabana <route> --no-vipc` - Disables video output to reduce CPU usage.
*   **DBC Preloading:** `./cabana --dbc my_car.dbc` - Loads a specific DBC file on startup.

Sources: [README.md:123-160](), [src/main.cc:58-71]()

### Persistence and Settings
Application state, including the last used stream type and UI geometry, is persisted using `QSettings` via the `Settings` singleton.
*   **Geometry:** `settings.geometry` and `settings.window_state` store the window size and layout.
*   **Recent Files:** `settings.recent_files` tracks DBC files.
*   **Live Logs:** When streaming from ZMQ/Panda, Cabana can log data to `~/cabana_live_stream/` if `settings.log_livestream` is enabled.

Sources: [src/modules/settings/settings.h:22-64](), [src/modules/settings/settings.cc:13-47]()

---

# Page: Connecting a Data Source

# Connecting a Data Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/modules/streams/asc_log.cc](src/modules/streams/asc_log.cc)
- [src/modules/streams/asc_log.h](src/modules/streams/asc_log.h)
- [src/modules/streams/candump_log.cc](src/modules/streams/candump_log.cc)
- [src/modules/streams/candump_log.h](src/modules/streams/candump_log.h)
- [src/modules/streams/device.cc](src/modules/streams/device.cc)
- [src/modules/streams/device.h](src/modules/streams/device.h)
- [src/modules/streams/panda.cc](src/modules/streams/panda.cc)
- [src/modules/streams/panda.h](src/modules/streams/panda.h)
- [src/modules/streams/route.cc](src/modules/streams/route.cc)
- [src/modules/streams/route.h](src/modules/streams/route.h)
- [src/modules/streams/socketcan.cc](src/modules/streams/socketcan.cc)
- [src/modules/streams/stream_selector.cc](src/modules/streams/stream_selector.cc)
- [src/modules/streams/stream_selector.h](src/modules/streams/stream_selector.h)
- [src/modules/streams/trc_log.cc](src/modules/streams/trc_log.cc)
- [src/modules/streams/zmq_load_dialog.cc](src/modules/streams/zmq_load_dialog.cc)
- [src/modules/streams/zmq_load_dialog.h](src/modules/streams/zmq_load_dialog.h)

</details>



Cabana supports a wide variety of data sources, ranging from static log files to live hardware captures and network streams. Users can connect to these sources either through the graphical `StreamSelector` dialog or via command-line interface (CLI) flags.

## Stream Selection Overview

The primary entry point for selecting a data source is the `StreamSelector` class [src/modules/streams/stream_selector.cc:16-18](). This dialog presents a tabbed interface where each tab corresponds to a specific `AbstractStreamWidget` implementation [src/modules/streams/stream_selector.cc:48-56]().

When a user selects a source and clicks "Open", the `StreamSelector` calls the `open()` method of the active widget, which instantiates a concrete subclass of `AbstractStream` [src/modules/streams/stream_selector.cc:63-70]().

### Data Source Architecture

The following diagram illustrates the relationship between the UI selection components and the underlying stream implementations.

**Stream Selection Entity Map**
```mermaid
graph TD
    subgraph "UI Layer (StreamSelector)"
        A["StreamSelector (QDialog)"] --> B["RouteWidget"]
        A --> C["AscLogWidget"]
        A --> D["PandaWidget"]
        A --> E["SocketCanWidget"]
        A --> F["DeviceWidget"]
    end

    subgraph "Core Layer (AbstractStream)"
        B -- "instantiates" --> G["ReplayStream"]
        C -- "instantiates" --> H["AscLogStream"]
        D -- "instantiates" --> I["PandaStream"]
        E -- "instantiates" --> J["SocketCanStream"]
        F -- "instantiates" --> K["DeviceStream"]
    end

    G -.-> L["openpilot Routes"]
    H -.-> M["ASC/TRC/Log Files"]
    I -.-> N["Panda Hardware"]
    J -.-> O["SocketCAN Interface"]
    K -.-> P["ZMQ/Msgq Network"]
```
**Sources:** [src/modules/streams/stream_selector.cc:48-56](), [src/modules/streams/route.cc:63-72](), [src/modules/streams/panda.cc:124-133](), [src/modules/streams/socketcan.cc:50-59]().

---

## Supported Input Sources

### 1. openpilot Routes
Routes are the native format for comma.ai's openpilot recordings. A route consists of multiple segments containing CAN logs and video files.

*   **Widget:** `RouteWidget` [src/modules/streams/route.h:8]()
*   **Implementation:** `ReplayStream` [src/modules/streams/route.cc:63]()
*   **Features:** Supports local directory browsing or remote route fetching via `RouteBrowserDialog` [src/modules/streams/route.cc:36-48](). Users can toggle specific camera streams (Road, Driver, Wide Road) [src/modules/streams/route.cc:26-31]().
*   **CLI Flag:** `cabana <route_name>` or `--demo` [README.md:96-101]().

### 2. Log Files (ASC, candump, TRC)
Cabana can ingest standard industry log formats and "stitch" multiple files into a single continuous timeline [README.md:181-187]().

| Format | Widget Class | Stream Class | Description |
| :--- | :--- | :--- | :--- |
| **Vector ASC** | `AscLogWidget` | `AscLogStream` | Generated by CANalyzer, CANoe, etc. [src/modules/streams/asc_log.cc:60]() |
| **candump** | `CandumpLogWidget` | `CandumpLogStream` | Linux SocketCAN `candump -l` format [src/modules/streams/candump_log.cc:60]() |
| **PEAK TRC** | `TrcLogWidget` | `TrcLogStream` | PEAK PCAN-View (v1.x and v2.x) [src/modules/streams/trc_log.cc:60]() |

### 3. Live Hardware (Panda & SocketCAN)
For real-time analysis, Cabana interfaces directly with hardware.

*   **Panda:** Connects via USB to a comma.ai Panda. The `PandaWidget` allows configuring CAN and CAN-FD speeds for up to three buses [src/modules/streams/panda.cc:75-117](). It identifies hardware types like `RED_PANDA` to enable FD options [src/modules/streams/panda.cc:65-66]().
*   **SocketCAN:** Connects to native Linux CAN interfaces (e.g., `can0`). The `SocketCanWidget` uses `QCanBus` to enumerate available system devices [src/modules/streams/socketcan.cc:37-39]().

### 4. Network Streams (ZMQ / Msgq)
Cabana can stream live data from a comma device over the network or via local message queues.

*   **ZMQ:** Used for remote streaming over IP. The `DeviceWidget` allows entering an IP address [src/modules/streams/device.cc:16-21]().
*   **Msgq:** Used for local inter-process communication on a device running openpilot.
*   **Diagnostics:** When connecting to a ZMQ stream, Cabana launches a `ZmqLoadDialog` which runs a `ZmqDiagnosticWorker` thread to verify Ping, Socket connectivity, ZMQ Handshake, and Ignition status [src/modules/streams/zmq_load_dialog.cc:42-117]().

---

## Data Flow: ZMQ Connection Example

The following diagram details the diagnostic and connection sequence for a ZMQ data source, bridging the UI interactions to the network logic.

**ZMQ Connection Sequence**
```mermaid
sequenceDiagram
    participant UI as DeviceWidget
    participant Dlg as ZmqLoadDialog
    participant W as ZmqDiagnosticWorker
    participant S as ZMQ/TCP Service

    UI->>Dlg: open(ip_address)
    Dlg->>W: start()
    W->>S: ICMP Ping
    W->>S: TCP Connect (Port 8023+)
    Note over W,S: get_zmq_port("can")
    W->>S: ZMQ Handshake (0xff...)
    W->>S: Sub "pandaStates"
    S-->>W: cereal::Event::PANDA_STATES
    W-->>Dlg: finished()
    Dlg->>Dlg: updateUI()
    Note over Dlg: If OK, return DeviceStream
```
**Sources:** [src/modules/streams/device.cc:47-54](), [src/modules/streams/zmq_load_dialog.cc:54-117](), [src/modules/streams/zmq_load_dialog.cc:193-201]().

---

## Command Line Interface (CLI)

Cabana provides several flags to bypass the `StreamSelector` and launch directly into a specific stream type.

| Flag | Argument | Description |
| :--- | :--- | :--- |
| `--demo` | N/A | Loads a built-in demo route [README.md:101](). |
| `--panda` | N/A | Connects to the first available Panda [README.md:107](). |
| `--panda-serial` | `<serial>` | Connects to a specific Panda by serial number [README.md:108](). |
| `--socketcan` | `<device>` | Connects to a SocketCAN device (e.g., `can0`) [README.md:109](). |
| `--zmq` | `<ip>` | Connects to a ZMQ stream at the specified IP [README.md:110](). |
| `--msgq` | N/A | Reads CAN messages from the local Msgq [README.md:106](). |
| `--dbc` | `<file>` | Automatically loads the specified DBC file on startup [README.md:114](). |

**Sources:** [README.md:95-119](), [src/modules/streams/stream_selector.cc:1-85]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_manager.cc](src/core/dbc/dbc_manager.cc)
- [src/core/dbc/dbc_manager.h](src/core/dbc/dbc_manager.h)
- [src/core/streams/abstract_stream.cc](src/core/streams/abstract_stream.cc)
- [src/core/streams/abstract_stream.h](src/core/streams/abstract_stream.h)
- [src/core/streams/message_state.cc](src/core/streams/message_state.cc)
- [src/core/streams/message_state.h](src/core/streams/message_state.h)
- [src/modules/system/stream_manager.h](src/modules/system/stream_manager.h)
- [src/modules/system/system_relay.cc](src/modules/system/system_relay.cc)
- [src/modules/system/system_relay.h](src/modules/system/system_relay.h)
- [src/tools/routeinfo.cc](src/tools/routeinfo.cc)

</details>



Cabana's architecture is built upon a reactive pipeline that transforms raw CAN data into structured, human-readable information. The system is divided into three primary layers: the **Stream Abstraction** (data ingestion and analysis), the **DBC Data Model** (structural definitions), and the **Global Management** layer (singletons that coordinate state across the application).

### System Overview

The following diagram illustrates the relationship between the core entities and how data flows from a source into the UI-ready snapshots.

```mermaid
graph TD
    subgraph "Data Ingestion (Producer Thread)"
        A["AbstractStream"] -- "processNewMessage()" --> B["MessageState"]
        B -- "update()" --> C["DataPattern Analysis"]
    end

    subgraph "Global Coordination (Singletons)"
        D["StreamManager"] -- "holds" --> A
        E["dbc::Manager"] -- "provides masks to" --> B
        F["QUndoStack"] -- "modifies" --> E
    end

    subgraph "UI Presentation (Main Thread)"
        G["MessageSnapshot"] -- "derived from" --> B
        H["MainWindow"] -- "observes" --> D
        I["MessageModel"] -- "observes" --> A
    end

    A -- "commitSnapshots()" --> G
    E -- "DBCFileChanged()" --> A
```
**Sources:** [src/core/streams/abstract_stream.h:35-138](), [src/modules/system/stream_manager.h:10-56](), [src/core/dbc/dbc_manager.h:17-68]()

---

### Stream Abstraction and CAN Event Pipeline

The stream layer abstracts the source of CAN data—whether it is a live SocketCAN interface, a Panda hardware device, or a recorded openpilot route.

*   **`AbstractStream`**: The base class for all data sources. It manages a `MonotonicBuffer` for memory-efficient `CanEvent` storage and coordinates the threading model between data producers and the UI consumer. [src/core/streams/abstract_stream.h:35-138]()
*   **`MessageState`**: Maintains the "hot" state of a specific CAN ID, including frequency calculation, bit-flip counters, and temporal masks. [src/core/streams/message_state.h:18-61]()
*   **Analysis Engine**: Inside `MessageState::update`, the system performs real-time pattern detection, classifying bytes as `Increasing`, `Decreasing`, `Toggle`, or `RandomlyNoisy`. [src/core/streams/message_state.cc:38-77]()

For details, see [Stream Abstraction and CAN Event Pipeline](#2.1).

**Sources:** [src/core/streams/abstract_stream.cc:19-30](), [src/core/streams/message_state.cc:104-132]()

---

### DBC Data Model

The DBC layer provides the "schema" for the raw CAN data. It defines how bits are grouped into signals and how those signals are scaled into physical values.

*   **`dbc::Manager`**: A global singleton (accessed via `GetDBC()`) that manages multiple `dbc::File` instances and maps them to specific CAN buses (sources). [src/core/dbc/dbc_manager.h:70-70]()
*   **Signal Definitions**: Handles complex layouts including big/little endianness, signed/unsigned values, and multiplexing (where signal definitions change based on a "multiplexor" bit).
*   **Masking**: The DBC manager provides bitmasks to the stream layer so that known signals can be filtered out during reverse-engineering sessions. [src/core/dbc/dbc_manager.cc:69-95]()

For details, see [DBC Data Model](#2.2).

**Sources:** [src/core/dbc/dbc_manager.h:17-68](), [src/core/dbc/dbc_manager.cc:156-161]()

---

### Global Singletons and Wiring

The application state is wired together using several key singletons and coordination patterns:

| Singleton | Class | Responsibility |
| :--- | :--- | :--- |
| `StreamManager` | `StreamManager` | Owns the active `AbstractStream`. Forwards stream signals (seeking, paused, updated) to the rest of the app. |
| `DBC Manager` | `dbc::Manager` | Central registry for all loaded DBC files and their bus assignments. |
| `Undo Stack` | `QUndoStack` | (Internal to MainWindow) Tracks all DBC modifications to provide robust Undo/Redo capabilities. |
| `System Relay` | `SystemRelay` | Handles global logging, download progress, and system-level event propagation. |

#### Code Entity Mapping

This diagram shows how specific code entities interact to fulfill a "Seek" request, bridging the gap between a user action and the internal state.

```mermaid
sequenceDiagram
    participant UI as "TimelineSlider"
    participant SM as "StreamManager::instance()"
    participant AS as "AbstractStream (ReplayStream)"
    participant MS as "MessageState"

    UI->>SM: emit seeking(seconds)
    SM->>AS: seekTo(seconds)
    Note over AS: Producer thread stops
    AS->>AS: updateSnapshotsTo(seconds)
    AS->>MS: init() with data at T=seconds
    AS->>SM: emit seekedTo(seconds)
    SM->>UI: Update UI elements
```

**Sources:** [src/modules/system/stream_manager.h:10-56](), [src/core/streams/abstract_stream.cc:111-170](), [src/modules/system/system_relay.h:5-15]()

---

### Undo/Redo Command System

All modifications to the DBC data model are encapsulated in command objects. This ensures that the `dbc::Manager` state remains consistent and that every change—from renaming a signal to changing a message size—can be reverted.

*   **Command Integration**: UI components do not call `dbc::Manager` directly for edits; instead, they push commands onto the global `QUndoStack`.
*   **Signal Propagation**: When a command executes, it calls the appropriate method on `dbc::Manager`, which then emits signals (e.g., `signalUpdated`, `maskUpdated`) that the `AbstractStream` and UI models observe. [src/core/dbc/dbc_manager.cc:69-85]()

For details, see [Undo/Redo Command System](#2.3).

**Sources:** [src/core/dbc/dbc_manager.h:51-59](), [src/core/streams/abstract_stream.cc:28-29]()

---

# Page: Stream Abstraction and CAN Event Pipeline

# Stream Abstraction and CAN Event Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/commands/commands.h](src/core/commands/commands.h)
- [src/core/streams/abstract_stream.cc](src/core/streams/abstract_stream.cc)
- [src/core/streams/abstract_stream.h](src/core/streams/abstract_stream.h)
- [src/core/streams/asc_log_stream.cc](src/core/streams/asc_log_stream.cc)
- [src/core/streams/asc_log_stream.h](src/core/streams/asc_log_stream.h)
- [src/core/streams/candump_log_stream.cc](src/core/streams/candump_log_stream.cc)
- [src/core/streams/candump_log_stream.h](src/core/streams/candump_log_stream.h)
- [src/core/streams/device_stream.cc](src/core/streams/device_stream.cc)
- [src/core/streams/file_stream.cc](src/core/streams/file_stream.cc)
- [src/core/streams/file_stream.h](src/core/streams/file_stream.h)
- [src/core/streams/live_stream.cc](src/core/streams/live_stream.cc)
- [src/core/streams/live_stream.h](src/core/streams/live_stream.h)
- [src/core/streams/message_state.cc](src/core/streams/message_state.cc)
- [src/core/streams/message_state.h](src/core/streams/message_state.h)
- [src/core/streams/panda_stream.cc](src/core/streams/panda_stream.cc)
- [src/core/streams/panda_stream.h](src/core/streams/panda_stream.h)
- [src/core/streams/replay_stream.cc](src/core/streams/replay_stream.cc)
- [src/core/streams/replay_stream.h](src/core/streams/replay_stream.h)
- [src/core/streams/socket_can_stream.h](src/core/streams/socket_can_stream.h)
- [src/core/streams/trc_log_stream.cc](src/core/streams/trc_log_stream.cc)
- [src/core/streams/trc_log_stream.h](src/core/streams/trc_log_stream.h)
- [src/tools/findsimilarbits.cc](src/tools/findsimilarbits.cc)
- [src/utils/time_index.h](src/utils/time_index.h)

</details>



This page provides a deep dive into Cabana's stream architecture, which abstracts various data sources (Live ZMQ, openpilot routes, log files) into a unified temporal pipeline. It covers the memory management of CAN events, the state tracking for bit-level analysis, and the threading model that ensures UI responsiveness during high-bandwidth data processing.

## AbstractStream and Threading Model

The `AbstractStream` class [src/core/streams/abstract_stream.h:35-138]() serves as the base for all data providers. It implements a producer-consumer model where a background thread (specific to the stream type) ingests raw CAN data, and the main thread consumes "snapshots" of that data for UI rendering.

### The Pipeline Flow
1.  **Ingestion**: Background threads (e.g., `DeviceStream::streamThread` [src/core/streams/device_stream.cc:15-61]()) receive raw packets.
2.  **Allocation**: Raw data is converted into `CanEvent` structures using a `MonotonicBuffer` [src/core/streams/abstract_stream.cc:189-197]().
3.  **Processing**: The stream calls `processNewMessage` [src/core/streams/abstract_stream.cc:80-97](), updating the `MessageState` in the `shared_state_` map.
4.  **Commit**: Periodically (based on the application FPS), `commitSnapshots` [src/core/streams/abstract_stream.cc:32-68]() is called on the main thread. This synchronizes the `shared_state_` (protected by a mutex) to the `snapshot_map_` used by the UI.

### Class Relationship: Stream Specialization
The following diagram illustrates how different stream types inherit from the abstraction and where the thread boundaries lie.

**Stream Inheritance and Threading Architecture**
```mermaid
graph TD
    subgraph "Main Thread (Qt Event Loop)"
        A["AbstractStream"]
        B["MessageSnapshot"]
        C["commitSnapshots()"]
    end

    subgraph "Background Thread(s)"
        D["LiveStream"]
        E["FileStream"]
        F["ReplayStream"]
        G["processNewMessage()"]
    end

    A <|-- D
    A <|-- E
    A <|-- F

    D -- "streamThread()" --> G
    E -- "playbackThread()" --> G
    F -- "eventFilter()" --> G

    G -- "Mutex Lock" --> H["SharedState / MessageState"]
    H -- "Sync" --> C
    C --> B
```
**Sources:** [src/core/streams/abstract_stream.h:35-138](), [src/core/streams/live_stream.cc:44-46](), [src/core/streams/file_stream.cc:75-77](), [src/core/streams/replay_stream.cc:63-63]()

---

## CanEvent and Memory Layout

To handle millions of messages efficiently, Cabana uses a custom memory layout for CAN events. `CanEvent` [src/core/streams/abstract_stream.h:24-30]() uses a Flexible Array Member (FAM) to store payload data contiguously with metadata, minimizing heap fragmentation.

| Member | Type | Size | Description |
| :--- | :--- | :--- | :--- |
| `mono_ns` | `uint64_t` | 8 bytes | Monotonic timestamp in nanoseconds |
| `address` | `uint32_t` | 4 bytes | CAN Arbitration ID |
| `src` | `uint8_t` | 1 byte | Source bus ID |
| `size` | `uint8_t` | 1 byte | Data length (DLC) |
| `dat[]` | `uint8_t[]` | Variable | Raw CAN payload |

### MonotonicBuffer Allocation
Events are allocated using `MonotonicBuffer` [src/core/streams/abstract_stream.cc:21](), which allocates memory in large 6MB chunks [src/core/streams/abstract_stream.cc:12](). This ensures that `CanEvent` pointers remain valid for the lifetime of the application and provides $O(1)$ allocation performance.

**Sources:** [src/core/streams/abstract_stream.h:24-30](), [src/core/streams/abstract_stream.cc:12-21](), [src/core/streams/abstract_stream.cc:189-197]()

---

## Temporal Lookups with TimeIndex

For non-live streams (Replay/File), Cabana needs to quickly find messages near a specific timestamp (e.g., when seeking). The `TimeIndex` [src/utils/time_index.h]() provides $O(\log N)$ lookups by mapping timestamps to indices within the `events_` vector.

`AbstractStream::updateSnapshotsTo` [src/core/streams/abstract_stream.cc:111-170]() uses `time_index_map_` to determine the search bounds before performing a `std::ranges::upper_bound` search. This avoids scanning the entire history of a message ID to find the state at time $T$.

**Sources:** [src/core/streams/abstract_stream.cc:15-17](), [src/core/streams/abstract_stream.cc:126-130]()

---

## MessageState and Byte-Pattern Analysis

The `MessageState` class [src/core/streams/message_state.h:18-61]() tracks the evolution of a single message ID. It performs real-time frequency calculation and heuristic pattern analysis on every incoming byte.

### Pattern Detection Logic
The system classifies byte behavior into one of several `DataPattern` types [src/core/streams/message_state.h:11]():

1.  **Increasing/Decreasing**: Detected via a `trend_streak` counter [src/core/streams/message_state.cc:115-119](). If the byte value changes in the same direction for 4 consecutive updates (threshold defined in [src/core/streams/message_state.cc:12]()), it is marked as a trend.
2.  **Toggle**: Detected when the current delta is exactly the negative of the previous delta [src/core/streams/message_state.cc:112-113]().
3.  **RandomlyNoisy**: Identified using an Exponential Moving Average (EMA) of the change rate. If `toggle_ema` exceeds 0.55 [src/core/streams/message_state.cc:13](), the byte is considered noisy.

### Bit-Level Tracking
`MessageState` also maintains a `bit_flips` matrix [src/core/streams/message_state.h:35](), which counts the number of times each individual bit has transitioned. This is updated by XORing the new data with the old data and using `std::countr_zero` to locate changed bits [src/core/streams/message_state.cc:54-63]().

**Sources:** [src/core/streams/message_state.cc:104-132](), [src/core/streams/message_state.h:11-17](), [src/core/streams/message_state.cc:49-76]()

---

## The Snapshot Commit Cycle

The UI never reads directly from `MessageState` to avoid mutex contention. Instead, it reads from a `MessageSnapshot` [src/core/streams/message_state.h:63-82]().

### updateSnapshot Function
When `commitSnapshots` runs, it calls `updateSnapshot` [src/core/streams/abstract_stream.cc:44](), which performs the following:
1.  **Data Copy**: Copies raw bytes and bit-flip counters from the "master" `MessageState` to the snapshot.
2.  **Masking**: Applies the combined mask (DBC-defined signals + manually suppressed bits) [src/core/streams/message_state.cc:99-102]().
3.  **Color Calculation**: `computeColors` [src/core/streams/message_state.cc:210-221]() transforms the detected `DataPattern` into ARGB values.

### Adaptive Color Decay
Colors in the UI fade over time to represent data "freshness." The decay rate is adaptive: slow messages hold their color longer, while high-frequency messages fade quickly [src/core/streams/message_state.cc:179-182]().

**Entity Mapping: Data Flow to UI**
```mermaid
graph LR
    subgraph "Internal State"
        MS["MessageState"]
        BA["ByteAnalysis"]
    end

    subgraph "Presentation Layer"
        SNAP["MessageSnapshot"]
        COL["computeColors()"]
    end

    MS -- "updateByteAnalysis()" --> BA
    BA -- "commitSnapshots()" --> SNAP
    SNAP -- "current_sec" --> COL
    COL -- "ARGB" --> UI["MessageDelegate / BinaryView"]
```

**Sources:** [src/core/streams/abstract_stream.cc:32-68](), [src/core/streams/message_state.cc:173-204](), [src/core/streams/message_state.cc:208-221]()

---

# Page: DBC Data Model

# DBC Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/commands/commands.cc](src/core/commands/commands.cc)
- [src/core/dbc/dbc_file.cc](src/core/dbc/dbc_file.cc)
- [src/core/dbc/dbc_file.h](src/core/dbc/dbc_file.h)
- [src/core/dbc/dbc_manager.cc](src/core/dbc/dbc_manager.cc)
- [src/core/dbc/dbc_manager.h](src/core/dbc/dbc_manager.h)
- [src/core/dbc/dbc_message.cc](src/core/dbc/dbc_message.cc)
- [src/core/dbc/dbc_message.h](src/core/dbc/dbc_message.h)
- [src/core/dbc/dbc_signal.cc](src/core/dbc/dbc_signal.cc)
- [src/core/dbc/dbc_signal.h](src/core/dbc/dbc_signal.h)
- [src/modules/dbc/export.cc](src/modules/dbc/export.cc)

</details>



This page documents the internal representation of CAN database (DBC) files within Cabana. The DBC data model provides the structured schema used to interpret raw CAN frames into human-readable signals, managing bit layouts, physical conversions, and multiplexing logic.

## System Overview

Cabana's DBC implementation is centered around a hierarchical object model that mirrors the standard DBC file structure. The system is designed for high-performance parsing and real-time signal decoding during CAN stream playback.

### Data Entity Hierarchy

1.  **`dbc::Manager`**: A global singleton that manages multiple `dbc::File` instances and their association with CAN sources (buses) [src/core/dbc/dbc_manager.h:17-66]().
2.  **`dbc::File`**: Represents a single physical `.dbc` file, containing a collection of messages [src/core/dbc/dbc_file.h:10-45]().
3.  **`dbc::Msg`**: Represents a CAN message (`BO_` entry), defined by an ID, name, and size [src/core/dbc/dbc_message.h:48-72]().
4.  **`dbc::Signal`**: Represents an individual data field (`SG_` entry) within a message, including bit logic and scaling factors [src/core/dbc/dbc_signal.h:15-60]().

### Code Entity Association

The following diagram maps the logical DBC concepts to their specific C++ class implementations and relationships.

Title: DBC Class Relationships
```mermaid
graph TD
    subgraph "DBC Logic Space"
        Manager["dbc::Manager (Singleton)"]
        DBCFile["dbc::File"]
        DBCMsg["dbc::Msg"]
        DBCSig["dbc::Signal"]
    end

    subgraph "Data Storage"
        SourceMap["source_to_file (std::map)"]
        MsgMap["msgs (std::map)"]
        SigVec["sigs (std::vector)"]
    end

    Manager -- "manages" --> DBCFile
    DBCFile -- "contains" --> DBCMsg
    DBCMsg -- "contains" --> DBCSig

    Manager -- "lookup" --> SourceMap
    DBCFile -- "lookup" --> MsgMap
    DBCMsg -- "lookup" --> SigVec

    SourceMap -- "points to" --> DBCFile
    MsgMap -- "points to" --> DBCMsg
    SigVec -- "points to" --> DBCSig
```
Sources: [src/core/dbc/dbc_manager.h:61-62](), [src/core/dbc/dbc_file.h:43](), [src/core/dbc/dbc_message.h:68]()

---

## Signal Representation (`dbc::Signal`)

The `dbc::Signal` class is the primary unit of data interpretation. It handles the transition from raw bits to physical values.

### Bit Layout and Endianness
Cabana supports both Little Endian (Intel) and Big Endian (Motorola) formats.
*   **Start Bit**: The starting position of the signal in the data payload.
*   **MSB/LSB**: Internally, `computeMsbLsb()` calculates the Most Significant Bit and Least Significant Bit based on the endianness and start bit [src/core/dbc/dbc_signal.cc:18-27]().
*   **Bit Flipping**: For Big Endian signals, Cabana uses `flipBitPos()` to map between standard CAN bit numbering and the internal byte-array indices [src/core/dbc/dbc_signal.h:29]().

### Physical Conversion
The conversion from a raw integer `val` to a physical value follows the standard linear formula:
`physical_value = (raw_value * factor) + offset` [src/core/dbc/dbc_signal.cc:149]().

### Multiplexing
Signals can be one of three types [src/core/dbc/dbc_signal.h:31]():
1.  **Normal**: Standard signal present in every instance of the message.
2.  **Multiplexor**: A signal (usually type `M`) whose value determines how the rest of the message is interpreted.
3.  **Multiplexed**: A signal (type `mN`) that is only valid when the Multiplexor signal equals `N`.

The `parse()` function checks the `multiplexor` pointer and `multiplex_value` before attempting to decode a signal [src/core/dbc/dbc_signal.cc:100-105]().

Sources: [src/core/dbc/dbc_signal.h:15-60](), [src/core/dbc/dbc_signal.cc:18-27](), [src/core/dbc/dbc_signal.cc:141-150]()

---

## Message Representation (`dbc::Msg`)

The `dbc::Msg` class represents a CAN frame definition.

### Internal Update Logic
Whenever a signal is added or modified, `dbc::Msg::update()` is called to [src/core/dbc/dbc_message.cc:106-155]():
1.  **Sort Signals**: Signals are sorted by type (Multiplexor first), multiplex value, and start bit.
2.  **Assign Multiplexors**: Links multiplexed signals to their parent multiplexor signal.
3.  **Generate Mask**: Computes a bitmask representing all bits occupied by defined signals. This is used by the UI to highlight "defined" vs "undefined" bits.
4.  **Align Size**: Ensures the message mask is aligned to 8-byte boundaries.

Sources: [src/core/dbc/dbc_message.h:48-72](), [src/core/dbc/dbc_message.cc:106-155]()

---

## DBC Manager and File Management

`dbc::Manager` acts as the central coordinator for all DBC-related operations in the application.

### Multi-Source Support
Cabana allows different DBC files to be assigned to different CAN sources (buses).
*   **Global Source**: A DBC can be assigned to `GLOBAL_SOURCE_ID` (-1), making its definitions apply to all buses [src/core/dbc/dbc_manager.h:10-13]().
*   **Source Mapping**: The `source_to_file` map tracks which `File` instance is responsible for which source ID [src/core/dbc/dbc_manager.h:61]().

### Data Flow: Parsing and Loading
The parsing process uses regular expressions to extract data from the standard DBC text format.

Title: DBC Parsing Data Flow
```mermaid
graph LR
    File["DBC Text File"] --> Parser["dbc::File::parse()"]
    Parser --> RE_BO["RE_MESSAGE (BO_)"]
    Parser --> RE_SG["RE_SIGNAL (SG_)"]
    Parser --> RE_VAL["RE_VALUE_PAIR (VAL_)"]
    
    RE_BO --> MsgObj["dbc::Msg"]
    RE_SG --> SigObj["dbc::Signal"]
    RE_VAL --> ValTable["ValueTable (std::pair)"]
    
    SigObj --> MsgObj
    MsgObj --> FileObj["dbc::File"]
    FileObj --> Manager["dbc::Manager"]
```
Sources: [src/core/dbc/dbc_file.cc:11-18](), [src/core/dbc/dbc_file.cc:76-116](), [src/core/dbc/dbc_manager.cc:10-36]()

### Key Functions
| Function | Description |
| :--- | :--- |
| `open()` | Loads a DBC from a file or string and assigns it to specific sources [src/core/dbc/dbc_manager.cc:10-36](). |
| `findDBCFile(source)` | Retrieves the `File` associated with a specific bus, falling back to the global file if necessary [src/core/dbc/dbc_manager.cc:156-161](). |
| `msg(id)` | Helper to find a message definition using a `MessageId` (source + address) [src/core/dbc/dbc_manager.cc:128-131](). |
| `signalAdded/Updated` | Signals emitted by the manager to notify the UI (e.g., MessageList, BinaryView) of changes [src/core/dbc/dbc_manager.h:52-59](). |

Sources: [src/core/dbc/dbc_manager.h:17-66](), [src/core/dbc/dbc_manager.cc:1-185]()

---

## OpenDBC Integration

Cabana is tightly integrated with the `opendbc` project.

### Auto-loading and Fingerprinting
While not explicitly in the `dbc` namespace classes, the application uses the `car_fingerprint_to_dbc.json` mapping to automatically select the correct DBC file when a known vehicle route is loaded. This is facilitated by `dbc::Manager::open()` which can load these bundled files by name from the `data/opendbc/` directory.

### Value Tables
DBC value tables (`VAL_` entries) are parsed into `dbc::Signal::value_table` [src/core/dbc/dbc_file.cc:202-219](). These provide string labels for specific raw signal values (e.g., `0: "OFF", 1: "ON"`), which Cabana uses in the Signal Editor and Message History views via `dbc::Signal::formatValue()` [src/core/dbc/dbc_signal.cc:83-98]().

Sources: [src/core/dbc/dbc_file.cc:202-219](), [src/core/dbc/dbc_signal.cc:83-98]()

---

# Page: Undo/Redo Command System

# Undo/Redo Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/commands/commands.cc](src/core/commands/commands.cc)
- [src/core/commands/commands.h](src/core/commands/commands.h)
- [src/core/streams/panda_stream.h](src/core/streams/panda_stream.h)
- [src/modules/dbc/export.cc](src/modules/dbc/export.cc)

</details>



The Undo/Redo system in Cabana provides a robust mechanism for managing modifications to the DBC (Database CAN) structure. It is built upon the Qt Command Pattern, specifically utilizing `QUndoStack` and `QUndoCommand`. This architecture ensures that every user action—whether renaming a message, adding a signal, or modifying bit layouts—is reversible and traceable.

### Architecture Overview

The system centers around a global `QUndoStack` managed by the `UndoStack` namespace. All DBC modifications are encapsulated into command objects. When an action is performed in the UI, a command is pushed onto the stack, which then triggers the `redo()` method to apply the change.

#### Key Components

| Component | Role |
| :--- | :--- |
| `UndoStack::instance()` | A singleton providing the global `QUndoStack` for the application [src/core/commands/commands.cc:127-130](). |
| `QUndoCommand` | The base class for all reversible operations [src/core/commands/commands.h:3](). |
| `dbc::Manager` | The receiver of the commands; commands call methods like `updateMsg` or `addSignal` on the `dbc::Manager` instance [src/core/commands/commands.cc:31-31](). |

### Command Flow and UI Integration

The following diagram illustrates how a user interaction in the UI propagates through the command system to update the DBC model.

**DBC Edit Command Pipeline**
```mermaid
sequenceDiagram
    participant UI as "UI Component (e.g., SignalEditor)"
    participant US as "UndoStack::push()"
    participant CMD as "QUndoCommand (Concrete Instance)"
    participant DBC as "dbc::Manager (GetDBC())"

    UI->>CMD: "Construct(id, data)"
    UI->>US: "push(command)"
    US->>CMD: "redo()"
    CMD->>DBC: "updateMsg() / addSignal()"
    DBC-->>UI: "Signal: dbcChanged()"
```
Sources: [src/core/commands/commands.h:69-72](), [src/core/commands/commands.cc:31-31](), [src/core/commands/commands.cc:72-72]()

### Command Implementation Details

#### Message Commands

These commands handle modifications to CAN message definitions, including their names, sizes, and metadata.

*   **`EditMsgCommand`**: Handles updates to message name, size, transmitter node, and comments. It stores the `old_` state upon construction to allow for `undo()` restoration [src/core/commands/commands.cc:10-22]().
*   **`RemoveMsgCommand`**: Deletes a message. During `undo()`, it re-inserts the message and restores all its associated signals [src/core/commands/commands.cc:42-47]().

#### Signal Commands

Signal commands manage the lifecycle and properties of signals within a message.

*   **`AddSigCommand`**: Adds a new signal. If the message ID does not exist in the DBC, it automatically creates a new message placeholder using the current stream's message size [src/core/commands/commands.cc:66-69]().
*   **`RemoveSigCommand`**: Removes a signal. If the signal is a `Multiplexor`, it automatically identifies and removes all associated `Multiplexed` signals to maintain DBC integrity [src/core/commands/commands.cc:80-86]().
*   **`EditSignalCommand`**: Updates signal properties. It handles complex transitions, such as converting a `Multiplexor` back to a `Normal` signal, which requires converting all dependent multiplexed signals to normal signals [src/core/commands/commands.cc:103-114]().

### Data Entity Mapping

The following diagram maps the logical "Undo/Redo" actions to the specific classes and methods implemented in the codebase.

**Command Entity Mapping**
```mermaid
classDiagram
    class "UndoStack" {
        +instance() QUndoStack*
        +push(QUndoCommand*)
    }
    class "EditMsgCommand" {
        -MessageId id
        -QString new_name
        +redo() GetDBC()->updateMsg()
        +undo() GetDBC()->updateMsg()
    }
    class "AddSigCommand" {
        -dbc::Signal signal
        +redo() GetDBC()->addSignal()
        +undo() GetDBC()->removeSignal()
    }
    class "RemoveSigCommand" {
        -QList~dbc::Signal~ sigs
        +redo() GetDBC()->removeSignal()
        +undo() GetDBC()->addSignal()
    }
    
    "UndoStack" ..> "EditMsgCommand" : manages
    "UndoStack" ..> "AddSigCommand" : manages
    "UndoStack" ..> "RemoveSigCommand" : manages
    "EditMsgCommand" ..> "dbc::Manager" : updates
    "AddSigCommand" ..> "dbc::Manager" : updates
```
Sources: [src/core/commands/commands.h:10-67](), [src/core/commands/commands.cc:125-132]()

### Functional Logic in Commands

The implementation of `undo()` and `redo()` often involves more than simple value swapping. The commands ensure the DBC remains in a valid state.

| Command | `redo()` Logic | `undo()` Logic |
| :--- | :--- | :--- |
| **`AddSigCommand`** | Generates a unique name via `newSignalName`, sets max value based on bit size, and adds to DBC [src/core/commands/commands.cc:70-72](). | Removes the signal; if the command originally created the message, it removes the message as well [src/core/commands/commands.cc:60-63](). |
| **`EditSignalCommand`** | Iterates through a list of signal pairs (old/new) and calls `updateSignal` for each [src/core/commands/commands.cc:121-123](). | Iterates through the list in reverse-logic, calling `updateSignal` with the original `first` signal state [src/core/commands/commands.cc:118-120](). |
| **`RemoveMsgCommand`** | Removes the message from the DBC manager [src/core/commands/commands.cc:49-51](). | Re-adds the message and iterates through the cached signal list to restore every signal [src/core/commands/commands.cc:42-47](). |

Sources: [src/core/commands/commands.cc:1-124]()

---

# Page: Main Window and Application Shell

# Main Window and Application Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [assets/activity.svg](assets/activity.svg)
- [assets/circle-alert.svg](assets/circle-alert.svg)
- [assets/history.svg](assets/history.svg)
- [assets/list-tree.svg](assets/list-tree.svg)
- [assets/maximize-2.svg](assets/maximize-2.svg)
- [assets/video-off.svg](assets/video-off.svg)
- [resources.qrc](resources.qrc)
- [src/main.cc](src/main.cc)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)
- [src/widgets/guide_overlay.cc](src/widgets/guide_overlay.cc)
- [src/widgets/guide_overlay.h](src/widgets/guide_overlay.h)
- [src/widgets/status_bar.cc](src/widgets/status_bar.cc)
- [src/widgets/status_bar.h](src/widgets/status_bar.h)

</details>



The `MainWindow` class serves as the top-level coordinator for the Cabana application. It manages the application's lifecycle, orchestrates the interactions between various functional panels (Messages, Video, Charts, and Inspector), and provides the primary interface for stream and DBC file management.

## MainWindow Overview

`MainWindow` inherits from `QMainWindow` and acts as the central hub where all global singletons and UI components are integrated [src/mainwin.h:20-23](). It initializes the core UI layout, restores previous session states, and handles the transition between different data streams.

### Core Responsibilities
*   **Component Orchestration**: Manages the lifecycle of `MessageList`, `MessageInspector`, `ChartsPanel`, and `VideoPlayer` [src/mainwin.cc:29-38]().
*   **Stream Management**: Facilitates opening and closing of CAN data streams via the `StreamManager` [src/mainwin.cc:51]().
*   **DBC Integration**: Houses the `DbcController` to manage DBC file operations and bus assignments [src/mainwin.cc:30]().
*   **Persistence**: Saves and restores window geometry and dock states using the application's `Settings` [src/mainwin.cc:41-48]().

### Application Entry Point
The application starts in `main.cc`, which parses command-line arguments to determine the initial stream type (e.g., ZMQ, Panda, SocketCAN, or a route) before instantiating the `MainWindow` [src/main.cc:41-83]().

```mermaid
graph TD
    subgraph "Application Shell"
        A["main()"] --> B["createStream()"]
        B --> C["MainWindow"]
    end

    subgraph "MainWindow Components"
        C --> D["DbcController"]
        C --> E["ChartsPanel"]
        C --> F["MessageInspector"]
        C --> G["StatusBar"]
    end

    subgraph "System Singletons"
        C -.-> H["StreamManager"]
        C -.-> I["SystemRelay"]
        C -.-> J["UndoStack"]
    end
```
**Sources:** [src/main.cc:13-39](), [src/mainwin.cc:29-36](), [src/mainwin.cc:55-66]()

## Dock Layout and Session Persistence

Cabana utilizes a flexible dock-based UI layout. The main window is divided into several dockable areas that users can rearrange, float, or hide.

*   **Messages Dock**: Contains the `MessageList` for viewing active CAN traffic [src/mainwin.cc:166-173]().
*   **Video & Charts Dock**: A complex dock structure that houses the `VideoPlayer` and `ChartsPanel` [src/mainwin.cc:163]().
*   **Central Widget**: The `MessageInspector` is set as the central widget, providing the primary signal editing and binary visualization interface [src/mainwin.cc:33]().

### Persistence Logic
The window state is managed through the `Settings` singleton. Upon launch, `MainWindow` restores its previous geometry and dock arrangement [src/mainwin.cc:45-46](). Users can reset to the factory default layout via the **View -> Reset Window Layout** menu option [src/mainwin.cc:146]().

**Sources:** [src/mainwin.cc:161-173](), [src/mainwin.cc:41-48]()

## Stream Lifecycle and Status Monitoring

The `MainWindow` manages the transition between different data sources. When a stream is changed, the UI must update its internal state to reflect the new bus configuration and message history.

### Stream Transitions
When `openStream` is called, the window updates its status bar and triggers the `onStreamChanged` slot, which ensures all child widgets are synchronized with the new `AbstractStream` instance [src/mainwin.cc:30-33]().

### Status Bar and Metrics
The `StatusBar` provides real-time feedback on application health and stream performance [src/widgets/status_bar.h:9]():
*   **Metrics**: Displays CPU and Memory usage for the Cabana process [src/widgets/status_bar.cc:105-187]().
*   **Live Stats**: For `DeviceStream` (ZMQ/Panda), it monitors event frequency (Avg interval, events/sec) and data throughput [src/widgets/status_bar.cc:110-132]().
*   **Progress**: Shows download progress for remote routes being fetched via HTTP [src/widgets/status_bar.cc:189-198]().

**Sources:** [src/mainwin.cc:51](), [src/widgets/status_bar.cc:69-103](), [src/widgets/status_bar.cc:105-132]()

## DBC Controller Integration

While the `dbc::Manager` singleton handles the low-level parsing and storage of DBC data, `MainWindow` uses `DbcController` to bridge these models to the UI.

The `MainWindow` populates its **File** and **Manage** menus by delegating to the `DbcController`. This includes:
*   **File Operations**: New, Open, Save, and Save As for DBC files [src/mainwin.cc:89-112]().
*   **Recent Files**: A dynamically generated list of recently used DBCs [src/mainwin.cc:96-98]().
*   **Bus Management**: The "Manage DBC Files" menu allows users to assign specific DBC files to individual CAN buses [src/mainwin.cc:92-94]().

For a deep dive into how DBC files are mapped to buses and how auto-loading works, see [DBC Controller and File Management](#3.1).

**Sources:** [src/mainwin.cc:30](), [src/mainwin.cc:92-98](), [src/modules/dbc/dbc_controller.cc:178-200]()

## Settings and Configuration

Global application settings, such as UI theme, FPS limits, and chart configurations, are managed via the `Settings` class. `MainWindow` provides access to the `SettingsDialog` through the **File -> Settings** menu [src/mainwin.cc:114]().

Changes in settings are propagated via the `settings.changed` signal, which the `MainWindow` and its components listen to for real-time UI updates (e.g., updating metrics in the status bar) [src/mainwin.cc:61]().

For details on available configuration options and persistence, see [Settings and Application Configuration](#3.2).

**Sources:** [src/mainwin.cc:61](), [src/mainwin.cc:114](), [src/modules/settings/settings.h]()

## Child Pages
*   [DBC Controller and File Management](#3.1) — Details on `DbcController`, bus source assignment, and fingerprint-based auto-loading.
*   [Settings and Application Configuration](#3.2) — Documentation of the `Settings` class and the `SettingsDialog`.

---

# Page: DBC Controller and File Management

# DBC Controller and File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/commands/commands.cc](src/core/commands/commands.cc)
- [src/core/dbc/dbc_manager.cc](src/core/dbc/dbc_manager.cc)
- [src/core/dbc/dbc_manager.h](src/core/dbc/dbc_manager.h)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.cc](src/modules/dbc/export.cc)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)

</details>



The DBC Controller system manages the lifecycle of CAN database files (DBC) within Cabana. It acts as the bridge between the user interface, the underlying `dbc::Manager` data model, and the filesystem. It handles complex multi-bus assignments, automatic vehicle identification via fingerprints, and session persistence through recent file tracking.

## Architecture and Core Classes

The management of DBC data is split between a data-handling singleton and a UI-controller:

*   **`dbc::Manager`**: A global singleton that maintains the mapping between CAN sources (buses) and `dbc::File` objects [src/core/dbc/dbc_manager.h:17-66](). It handles the low-level logic of adding/removing signals and messages [src/core/dbc/dbc_manager.cc:69-111]().
*   **`DbcController`**: A controller class owned by `MainWindow` that provides high-level file operations (Open, Save, Export) and populates the application's menu system [src/modules/dbc/dbc_controller.h:14-48]().

### DBC File Entity Mapping
Cabana supports loading different DBC files for different CAN buses simultaneously.

| Entity | Description |
| :--- | :--- |
| **`SourceSet`** | A `std::set<int>` representing one or more CAN bus IDs [src/core/dbc/dbc_manager.h:12](). |
| **`SOURCE_ALL`** | A special set containing `GLOBAL_SOURCE_ID` (-1), indicating the DBC applies to all buses [src/core/dbc/dbc_manager.h:10-13](). |
| **`dbc::File`** | Represents a single physical `.dbc` file or an in-memory buffer [src/core/dbc/dbc_manager.h:8](). |
| **`source_to_file`** | A map in `dbc::Manager` that links specific bus IDs to a shared pointer of a `dbc::File` [src/core/dbc/dbc_manager.h:61](). |

### Data Flow: Loading a DBC
```mermaid
graph TD
    subgraph "UI Layer"
        A["MainWindow Menu"] -->|trigger| B["DbcController::openFile()"]
        B --> C["QFileDialog"]
    end

    subgraph "Controller Layer"
        C -->|filename| D["DbcController::loadFile()"]
        D --> E["dbc::Manager::open()"]
    end

    subgraph "Data Layer"
        E --> F{"File already open?"}
        F -->|No| G["Create dbc::File"]
        F -->|Yes| H["Get existing dbc::File"]
        G --> I["dbc::Manager::assignSources()"]
        H --> I
        I --> J["Update source_to_file map"]
        J --> K["Emit DBCFileChanged()"]
    end

    K -->|signal| L["MainWindow::DBCFileChanged()"]
    L --> M["Refresh UI Panels"]
```
**Sources:** [src/modules/dbc/dbc_controller.cc:36-59](), [src/core/dbc/dbc_manager.cc:10-23](), [src/mainwin.cc:62]()

## File Management Operations

### Multi-Bus Source Assignment
The `DbcController::populateManageMenu` function generates a dynamic menu for per-bus management. For every detected bus in the current stream, it creates a sub-menu that allows assigning a specific DBC to that bus, its "sent" counterpart (+128), and its "blocked" counterpart (+192) [src/modules/dbc/dbc_controller.cc:183-200]().

### Auto-Loading and Fingerprinting
Cabana can automatically load the correct DBC file based on the car's fingerprint (detected by openpilot).
1.  **Initialization**: `DbcController` loads `data/opendbc/car_fingerprint_to_dbc.json` on startup [src/modules/dbc/dbc_controller.cc:25-29]().
2.  **Lookup**: When a stream provides a fingerprint, `loadFromFingerprint` queries the JSON map to find the corresponding DBC filename [src/modules/dbc/dbc_controller.cc:78-85]().
3.  **Loading**: The file is retrieved from the local `opendbc` directory via `GetOpendbcFilePath` [src/modules/dbc/dbc_controller.cc:20-22]().

### Dirty-State and Undo Integration
DBC modifications are tracked via the `QUndoStack` [src/core/commands/commands.cc:127-132](). 
*   **Dirty State**: The `MainWindow` title and save actions are updated based on `UndoStack::cleanChanged` [src/mainwin.cc:63]().
*   **Reminders**: Before closing or opening a new file, `DbcController::remindSaveChanges()` (logic typically involving checking the clean state of the undo stack) ensures user data is not lost [src/modules/dbc/dbc_controller.cc:32, 109]().
*   **Saving**: When a file is successfully saved, `UndoStack::setClean()` is called to reset the dirty flag [src/modules/dbc/dbc_controller.cc:120, 133]().

## Exporting Data

Cabana provides utilities to export raw CAN traffic or parsed signal values to CSV format.

| Function | File | Description |
| :--- | :--- | :--- |
| `exportMessagesToCSV` | [src/modules/dbc/export.cc:8-20]() | Exports `time, addr, bus, data` (hex) for all events or a specific MessageId. |
| `exportSignalsToCSV` | [src/modules/dbc/export.cc:22-42]() | Exports parsed signal values. Columns include `time, addr, bus` followed by every signal name in the message. |

**Sources:** [src/modules/dbc/export.cc:1-43]()

## Code Entity Map: DBC Interaction

The following diagram maps UI actions to the specific functions within the `DbcController` and `dbc::Manager` that execute them.

```mermaid
sequenceDiagram
    participant U as User (UI)
    participant C as DbcController
    participant M as dbc::Manager
    participant F as dbc::File

    U->>C: Click "Save DBC"
    C->>M: allFiles()
    M-->>C: vector<shared_ptr<File>>
    loop for each File
        C->>F: isEmpty()
        C->>C: saveFile(File*)
        C->>F: save()
    end
    C->>U: statusMessage("File saved")

    U->>C: Paste from Clipboard
    C->>U: QClipboard::text()
    C->>M: open(sources, name, content)
    M->>F: new File(name, content)
    M->>M: assignSources()
    M-->>C: bool success
    C->>U: QMessageBox (Success/Fail)
```
**Sources:** [src/modules/dbc/dbc_controller.cc:87-91](), [src/modules/dbc/dbc_controller.cc:116-125](), [src/modules/dbc/dbc_controller.cc:61-74](), [src/core/dbc/dbc_manager.cc:25-36]()

## Menu Population Logic

`DbcController` is responsible for maintaining several dynamic menus in the `MainWindow`:

1.  **Recent Files**: Populated from `settings.recent_files`. It displays the last 10 opened DBC paths [src/modules/dbc/dbc_controller.cc:151-163]().
2.  **OpenDBC Files**: Scans the `data/opendbc/` directory for all `*.dbc` files and adds them to a searchable menu [src/modules/dbc/dbc_controller.cc:165-176]().
3.  **Manage Menu**: Provides a per-bus breakdown, showing which DBC is currently assigned to which CAN source [src/modules/dbc/dbc_controller.cc:178-200]().

**Sources:**
- [src/modules/dbc/dbc_controller.cc:151-200]()
- [src/mainwin.cc:92-102]()

---

# Page: Settings and Application Configuration

# Settings and Application Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConstruct](SConstruct)
- [src/SConscript](src/SConscript)
- [src/core/streams/device_stream.h](src/core/streams/device_stream.h)
- [src/modules/settings/settings.cc](src/modules/settings/settings.cc)
- [src/modules/settings/settings.h](src/modules/settings/settings.h)
- [src/modules/settings/settings_dialog.cc](src/modules/settings/settings_dialog.cc)
- [src/modules/settings/settings_dialog.h](src/modules/settings/settings_dialog.h)

</details>



The `Settings` and `SettingsDialog` components manage the application's persistent state, user preferences, and UI configuration. Cabana uses a centralized settings model that handles everything from visual themes and rendering performance (FPS) to session data like recent files and window geometry.

## The Settings Model

The `Settings` class is a singleton-like object (exported as a global `extern Settings settings`) that inherits from `QObject`. It acts as a data container for all configurable parameters in the application [src/modules/settings/settings.h:11-12]().

### Configuration Parameters

The settings are categorized into several functional areas:

| Category | Parameter | Description |
| :--- | :--- | :--- |
| **Performance** | `fps` | UI refresh rate (10-100 Hz) [src/modules/settings/settings.h:26]() |
| **Data Buffer** | `max_cached_minutes` | Maximum duration of CAN data kept in memory [src/modules/settings/settings.h:27]() |
| **Visuals** | `theme` | UI color theme (Automatic, Light, Dark) [src/modules/settings/settings.h:32]() |
| **Charts** | `chart_height`, `chart_range` | Default height (pixels) and time window (seconds) for charts [src/modules/settings/settings.h:28-30]() |
| **DBC Editing** | `drag_direction` | Bit order logic when dragging to create signals [src/modules/settings/settings.h:43]() |
| **Logging** | `log_livestream`, `log_path` | Controls whether live streams are recorded to disk [src/modules/settings/settings.h:34-35]() |
| **Persistence** | `geometry`, `window_state` | Saved window size, position, and layout state [src/modules/settings/settings.h:38-40]() |

### Persistence Mechanism

Cabana uses `QSettings` with the organization name `"cabana"` to persist data across application restarts [src/modules/settings/settings.cc:14](). Persistence is implemented using a template-based visitor pattern in the `settings_op` function.

**Persistence Flow:**
1.  **Loading:** The `Settings` constructor calls `settings_op` with a lambda that reads values from `QSettings` and populates the member variables [src/modules/settings/settings.cc:52-56]().
2.  **Saving:** The `Settings` destructor calls `settings_op` with a lambda that writes current member values back to `QSettings` [src/modules/settings/settings.cc:58-60]().

**Entity Mapping: Persistence Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        S["Settings Class"]
        SO["settings_op&lt;SettingOperation&gt;"]
        QS["QSettings(\"cabana\")"]
        SD["~Settings()"]
        SC["Settings()"]
    end

    subgraph "Natural Language Space"
        D["Disk Persistence"]
        L["Load on Startup"]
        SV["Save on Exit"]
    end

    SC -->|calls| SO
    SD -->|calls| SO
    SO -->|interfaces| QS
    QS -->|writes to| D
    L --> SC
    SV --> SD
```
Sources: [src/modules/settings/settings.h:11-64](), [src/modules/settings/settings.cc:10-61]()

## SettingsDialog and UI Propagation

The `SettingsDialog` provides the interface for users to modify these configurations. It is organized into groups: General, New Signal Settings, Chart, and Live Stream Logging [src/modules/settings/settings_dialog.cc:20-54]().

### The Change Propagation Pipeline

When a user modifies settings and clicks "Ok", the following sequence occurs:
1.  `SettingsDialog::save()` is invoked [src/modules/settings/settings_dialog.cc:86]().
2.  Values from UI widgets (e.g., `QSpinBox`, `QComboBox`) are copied into the global `settings` object [src/modules/settings/settings_dialog.cc:93-98]().
3.  The `settings.changed()` signal is emitted [src/modules/settings/settings_dialog.cc:99]().
4.  UI components throughout the application (such as the Message List, Charts, or Binary View) that are connected to this signal update their internal state or trigger a repaint.

**Data Flow: Settings Update**
```mermaid
sequenceDiagram
    participant User
    participant SD as SettingsDialog
    participant S as Settings (Global)
    participant UI as UI Components (Charts/List)

    User->>SD: Change FPS/Theme
    User->>SD: Click OK
    SD->>SD: save()
    SD->>S: Update member variables
    SD->>S: emit changed()
    S-->>UI: changed() signal received
    UI->>UI: update()/refresh()
```
Sources: [src/modules/settings/settings_dialog.cc:86-101](), [src/modules/settings/settings.h:63]()

## Key Implementation Details

### Theme Management
Cabana supports light and dark modes. When the theme is changed in the dialog, it calls `utils::setTheme(settings.theme)` immediately before emitting the change signal to ensure the application's palette is updated [src/modules/settings/settings_dialog.cc:88-92]().

### Live Stream Logging
If `log_livestream` is enabled, Cabana records incoming live data to the path specified in `log_path`. The default path is initialized to a `cabana_live_stream` folder in the user's home directory [src/modules/settings/settings.cc:51]().

### Drag Direction Logic
The `DragDirection` enum defines how bit selection behaves in the Binary View:
- `MsbFirst`: Most Significant Bit first.
- `LsbFirst`: Least Significant Bit first.
- `AlwaysLE`: Force Little Endian.
- `AlwaysBE`: Force Big Endian.

This setting directly influences the `Signal` creation logic when users interact with the bit grid [src/modules/settings/settings.h:15-20]().

**Entity Mapping: UI Components to Settings**
| UI Component | Setting Dependency | Signal Handling |
| :--- | :--- | :--- |
| `MainWindow` | `window_state`, `geometry` | Restores layout on startup [src/modules/settings/settings.cc:23-24]() |
| `ChartsPanel` | `chart_height`, `chart_range` | Adjusts vertical scaling and time window [src/modules/settings/settings.cc:18-19]() |
| `SignalEditor` | `sparkline_range` | Determines time width of inline sparklines [src/modules/settings/settings.cc:30]() |
| `StreamManager` | `fps` | Controls frequency of data refresh signals [src/modules/settings/settings.cc:16]() |

Sources: [src/modules/settings/settings.h:15-60](), [src/modules/settings/settings_dialog.cc:17-101](), [src/modules/settings/settings.cc:10-56]()

---

# Page: Message List Panel

# Message List Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/message_list/message_header.cc](src/modules/message_list/message_header.cc)
- [src/modules/message_list/message_header.h](src/modules/message_list/message_header.h)
- [src/modules/message_list/message_list.cc](src/modules/message_list/message_list.cc)
- [src/modules/message_list/message_list.h](src/modules/message_list/message_list.h)
- [src/modules/message_list/message_model.cc](src/modules/message_list/message_model.cc)
- [src/modules/message_list/message_model.h](src/modules/message_list/message_model.h)
- [src/modules/message_list/message_table.cc](src/modules/message_list/message_table.cc)
- [src/modules/message_list/message_table.h](src/modules/message_list/message_table.h)

</details>



The **Message List Panel** provides a high-level tabular view of all CAN messages detected in the current stream. It serves as the primary navigation interface for Cabana, allowing users to filter, sort, and select messages for deeper inspection in the [Message Inspector](#5).

The panel is implemented via the `MessageList` class [src/modules/message_list/message_list.h:15-15](), which orchestrates a Model-View-Delegate architecture to handle high-frequency CAN data updates without UI degradation.

### System Architecture

The following diagram illustrates the relationship between the UI components and the underlying data models.

**Message List Component Map**
```mermaid
graph TD
    subgraph "View Layer (MessageList)"
        ML["MessageList (QWidget)"] --> MT["MessageTable (QTreeView)"]
        ML --> MH["MessageHeader (QHeaderView)"]
        MT --> MD["MessageDelegate (QStyledItemDelegate)"]
    end

    subgraph "Data Layer"
        MM["MessageModel (QAbstractTableModel)"]
        SM["StreamManager"]
        DB["dbc::Manager"]
    end

    MT -- "displays" --> MM
    MH -- "sets filters on" --> MM
    MM -- "fetches snapshots" --> SM
    MM -- "queries definitions" --> DB
    MD -- "renders hex for" --> MM
```
Sources: [src/modules/message_list/message_list.cc:16-55](), [src/modules/message_list/message_model.h:11-11]()

### Core Components

The panel consists of several specialized classes working in concert:

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Main Container** | `MessageList` | Manages the toolbar, layout, and signal routing between the table and the rest of the app [src/modules/message_list/message_list.h:15-53](). |
| **Table View** | `MessageTable` | A optimized `QTreeView` subclass that disables expensive branch rendering and handles horizontal scrolling via Shift+Wheel [src/modules/message_table.cc:8-32](). |
| **Header** | `MessageHeader` | A custom header that embeds `DebouncedLineEdit` widgets for per-column filtering [src/modules/message_list/message_header.h:9-31](). |
| **Data Model** | `MessageModel` | Aggregates data from `StreamManager` and `dbc::Manager`, handling sorting and filtering logic [src/modules/message_list/message_model.h:11-85](). |
| **Renderer** | `MessageDelegate` | Performs custom painting of the hex data column with byte-level colorization [src/modules/message_list/message_list.cc:23-23](). |

Sources: [src/modules/message_list/message_list.cc:16-24](), [src/modules/message_list/message_table.cc:8-18](), [src/modules/message_list/message_header.cc:42-52]()

### Filtering and Interaction

The `MessageHeader` provides an integrated filtering UI. It maps user input to the `MessageModel` to reduce the visible message set [src/modules/message_list/message_header.cc:20-31]().

*   **Text Filtering:** Applied to Name, Node, and ID columns.
*   **Range Filtering:** Numeric columns (Bus, ID, Freq, Count) support range syntax (e.g., `10-20`, `10-`, `-20`) [src/modules/message_list/message_model.cc:101-124]().
*   **Hex Filtering:** The Data column allows filtering by specific hex byte patterns.

The toolbar provides global bit suppression controls:
*   **Mute Active:** Silences currently changing bits to isolate new transitions [src/modules/message_list/message_list.cc:65-68]().
*   **Mute Defined:** Hides bit activity for bits already assigned to a signal in the DBC [src/modules/message_list/message_list.cc:79-81]().

### Data Flow and Update Cycle

The panel responds to `StreamManager::snapshotsUpdated` to refresh live data [src/modules/message_list/message_list.cc:103-103]().

**Message Update Pipeline**
```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant MM as MessageModel
    participant MT as MessageTable
    participant MD as MessageDelegate

    SM->>MM: snapshotsUpdated(ids, rebuild_required)
    alt structure changed
        MM->>MM: rebuild()
        MM->>MT: modelReset()
    else partial update
        MM->>MM: update Item::is_active
        MM->>MT: dataChanged(FREQ to DATA)
    end
    MT->>MD: paint(painter, index)
    MD->>MT: renders hex pixmap
```
Sources: [src/modules/message_list/message_model.cc:145-166](), [src/modules/message_list/message_list.cc:103-103]()

---

## Sub-Pages

### [MessageModel: Data Aggregation and Filtering](#4.1)
Deep dive into `MessageModel` (`QAbstractTableModel`): rebuild lifecycle, partial update optimization, DBC placeholder integration, filtering engine (text/numeric ranges), sorting, and inactive message visibility.

### [MessageDelegate: Hex Rendering and Colorization](#4.2)
Explains `MessageDelegate`'s custom painting pipeline: hex pixmap cache (256×3 states), byte-level ARGB colorization, 8-byte grouping gaps, `sizeForBytes` calculation, HiDPI support, and the `DataRef` structure bridging `MessageModel` and `MessageHistoryModel`.

---

# Page: MessageModel: Data Aggregation and Filtering

# MessageModel: Data Aggregation and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/message_list/message_header.cc](src/modules/message_list/message_header.cc)
- [src/modules/message_list/message_header.h](src/modules/message_list/message_header.h)
- [src/modules/message_list/message_list.cc](src/modules/message_list/message_list.cc)
- [src/modules/message_list/message_list.h](src/modules/message_list/message_list.h)
- [src/modules/message_list/message_model.cc](src/modules/message_list/message_model.cc)
- [src/modules/message_list/message_model.h](src/modules/message_list/message_model.h)

</details>



The `MessageModel` is a `QAbstractTableModel` responsible for aggregating CAN message data from live streams and DBC definitions into a structured format for the `MessageList` panel. It implements a sophisticated filtering engine, supports dynamic sorting, and optimizes UI updates through partial model refreshes.

### Core Data Structures

The model represents each row using the `MessageModel::Item` structure, which bridges the gap between raw CAN snapshots and human-readable DBC metadata.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `MessageId` | Unique identifier (source/bus + address). [src/modules/message_list/message_model.h:18]() |
| `name` | `QString` | DBC message name or `[0xADDR]` placeholder. [src/modules/message_list/message_model.h:19]() |
| `data` | `const MessageSnapshot*` | Pointer to the latest CAN frame data and metadata. [src/modules/message_list/message_model.h:21]() |
| `is_active` | `bool` | Indicates if the message has been received within the last activity window. [src/modules/message_list/message_model.h:23]() |
| `freq_str` | `QString` | Cached string representation of the message frequency. [src/modules/message_list/message_model.h:25]() |

**Sources:** [src/modules/message_list/message_model.h:15-26]()

---

### Data Flow and Lifecycle

The `MessageModel` acts as a consumer of the `StreamManager`'s event pipeline. It reacts to snapshot updates and DBC changes to maintain an accurate view of the CAN bus.

#### Message Aggregation Pipeline
The `fetchItems()` function performs the primary data aggregation [src/modules/message_list/message_model.cc:168](). It iterates through all active `snapshots` from the `StreamManager` and merges them with messages defined in the `dbc::Manager` [src/modules/message_list/message_model.cc:169-172]().

1.  **Snapshot Processing**: Iterates through live CAN data. If a message is defined in the DBC, it attaches the metadata; otherwise, it creates a placeholder [src/modules/message_list/message_model.cc:205-214]().
2.  **DBC Integration**: If `show_inactive_` is enabled, it adds messages defined in the DBC that have not yet appeared in the live stream [src/modules/message_list/message_model.cc:216-222]().
3.  **Filtering**: Each potential item is passed through `matchesFilter()` before being added to the internal `items_` vector [src/modules/message_list/message_model.cc:195]().

#### Model Rebuild vs. Partial Update
To maintain performance at high message rates, the model distinguishes between structural changes and value updates:

*   **Rebuild (`rebuild()`)**: Triggered when the message count changes or IDs are modified (e.g., a new message appears or DBC is loaded). It uses `beginResetModel()` if the structure changes significantly [src/modules/message_list/message_model.cc:126-143]().
*   **Partial Update (`onSnapshotsUpdated()`)**: Triggered by `StreamManager::snapshotsUpdated`. If the model structure is stable, it only emits `dataChanged()` for the specific columns that change frequently: `FREQ`, `COUNT`, and `DATA` [src/modules/message_list/message_model.cc:145-166]().

**Sources:** [src/modules/message_list/message_model.cc:126-225](), [src/modules/message_list/message_list.cc:103-105]()

---

### Filtering Engine

The filtering engine supports text-based matching and numeric range queries. Filters are managed via `MessageHeader`, which hosts `DebouncedLineEdit` editors for each column [src/modules/message_list/message_header.cc:46-52]().

#### Numeric Range Parsing
For columns like `SOURCE`, `ADDRESS`, `FREQ`, and `COUNT`, the model parses strings into `FilterRange` objects [src/modules/message_list/message_model.cc:92-95]().

*   **Exact Match**: `10`
*   **Range**: `10-20`
*   **Minimum**: `10-`
*   **Maximum**: `-20`
*   **Hexadecimal**: The `ADDRESS` column automatically parses input as base-16 [src/modules/message_list/message_model.cc:93]().

#### Filtering Logic Diagram
This diagram illustrates how user input in the `MessageHeader` editors is transformed into a filtered view in the `MessageModel`.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_Input["User types '0x100-0x200' in Address Filter"]
        UI_Name["User types 'STEER' in Name Filter"]
    end

    subgraph "Code Entity Space (Logic)"
        Header["MessageHeader::updateFilters()"]
        Model_Set["MessageModel::setFilterStrings()"]
        Parser["MessageModel::parseFilter()"]
        Matcher["MessageModel::matchesFilter()"]
        ItemData["MessageModel::Item (address=0x150)"]
    end

    UI_Input --> Header
    UI_Name --> Header
    Header -- "QMap<int, QString>" --> Model_Set
    Model_Set -- "base=16" --> Parser
    Parser -- "FilterRange {min: 256, max: 512}" --> Matcher
    ItemData --> Matcher
    Matcher -- "true/false" --> Rebuild["MessageModel::rebuild()"]
```
**Sources:** [src/modules/message_list/message_model.cc:78-124](), [src/modules/message_list/message_header.cc:20-31]()

---

### Sorting and Inactive Visibility

#### Dynamic Sorting
The model implements custom sorting logic in `sortItems()` [src/modules/message_list/message_model.cc:227]().
*   **Numeric Sort**: Applied to `SOURCE`, `ADDRESS`, `FREQ`, and `COUNT`.
*   **String Sort**: Applied to `NAME` and `NODE`.
*   **Frequency Throttling**: To prevent UI flickering, sorting on dynamic columns (like `FREQ`) is throttled using `sort_threshold_`, which ensures the view only re-sorts at a rate relative to the application's FPS settings [src/modules/message_list/message_model.cc:146-149]().

#### Inactive Message Visibility
Users can toggle the visibility of "Inactive" messages (those defined in DBC but not currently on the bus).
*   When `show_inactive_` is false, `fetchItems()` only includes items where `data->is_active` is true [src/modules/message_list/message_model.cc:209]().
*   Inactive messages are rendered with a specific visual style (typically greyed out) via the `MessageDelegate`.

**Sources:** [src/modules/message_list/message_model.cc:73-76](), [src/modules/message_list/message_model.cc:227-250]()

---

### Implementation Overview

The following diagram maps the relationship between the `MessageModel` and the surrounding CAN data systems.

```mermaid
classDiagram
    class AbstractStream {
        <<interface>>
        +snapshots() QMap
    }
    class StreamManager {
        +snapshotsUpdated(set<MessageId>*) signal
    }
    class MessageModel {
        -items_: vector<Item>
        -compiled_filters_: vector<CompiledFilter>
        +rebuild()
        +onSnapshotsUpdated()
        +matchesFilter(Item) bool
    }
    class MessageHeader {
        -editors_: QMap<int, DebouncedLineEdit*>
        +updateFilters()
    }
    class dbc_Manager {
        +msg(MessageId) Msg*
    }

    StreamManager --> AbstractStream : accesses
    MessageModel --> StreamManager : connects to snapshotsUpdated
    MessageModel --> dbc_Manager : fetches Msg metadata
    MessageHeader --> MessageModel : calls setFilterStrings
    MessageModel ..> AbstractStream : reads snapshots()
```

**Sources:** [src/modules/message_list/message_model.h:11-85](), [src/modules/message_list/message_list.cc:99-114](), [src/modules/message_list/message_header.cc:5-18]()

---

# Page: MessageDelegate: Hex Rendering and Colorization

# MessageDelegate: Hex Rendering and Colorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/message_list/message_delegate.cc](src/modules/message_list/message_delegate.cc)
- [src/modules/message_list/message_delegate.h](src/modules/message_list/message_delegate.h)
- [src/modules/message_list/message_table.cc](src/modules/message_list/message_table.cc)
- [src/modules/message_list/message_table.h](src/modules/message_list/message_table.h)

</details>



The `MessageDelegate` class is a specialized `QStyledItemDelegate` responsible for the high-performance rendering of CAN message data within the `MessageTable` and `MessageHistory` views. It implements a custom painting pipeline that handles byte-level colorization, hex character caching, and precise layout management for variable-length CAN payloads.

### Architecture and Data Flow

`MessageDelegate` acts as a bridge between the data models (`MessageModel` or `MessageHistoryModel`) and the screen. It uses a `DataRef` structure to abstract the source of the CAN data, allowing the same rendering logic to be applied to both live message lists and historical log views.

#### DataRef Structure
The `DataRef` struct is a lightweight container used to pass byte arrays and color information from the models to the delegate's internal drawing functions [src/modules/message_list/message_delegate.h:28-32]().

| Member | Type | Description |
| :--- | :--- | :--- |
| `len` | `uint8_t` | The length of the CAN message (0-64 bytes). |
| `bytes` | `const std::array<uint8_t, 64>*` | Pointer to the raw byte data. |
| `colors` | `const std::array<uint32_t, 64>*` | Pointer to ARGB color values for each byte. |

#### Component Interaction Diagram
The following diagram illustrates how `MessageDelegate` retrieves data through `getDataRef` and selects the appropriate rendering path.

**MessageDelegate Rendering Pipeline**
```mermaid
graph TD
    subgraph "Model Layer"
        MM["MessageModel"]
        MHM["MessageHistoryModel"]
    end

    subgraph "MessageDelegate"
        GDR["getDataRef(index)"]
        DR["DataRef"]
        P["paint()"]
        DIT["drawItemText()"]
        DHD["drawHexData()"]
        UPC["updatePixmapCache()"]
    end

    MM -->|static_cast| GDR
    MHM -->|static_cast| GDR
    GDR --> DR
    P -->|Check ColumnTypeRole| DIT
    P -->|Check ColumnTypeRole| DHD
    DHD --> UPC
    UPC -->|"hex_pixmap_table_"| DHD
```
Sources: [src/modules/message_list/message_delegate.cc:29-39](), [src/modules/message_list/message_delegate.cc:63-83](), [src/modules/message_list/message_delegate.h:28-32]()

### Hex Pixmap Caching

To ensure smooth scrolling and low CPU usage during high-frequency CAN updates, `MessageDelegate` does not render hex text directly using `drawText` for every cell. Instead, it maintains a `hex_pixmap_table_`, which is a 2D cache of pre-rendered hex characters [src/modules/message_list/message_delegate.h:44]().

- **Cache Dimensions**: 256 entries (0x00 to 0xFF) × 3 states (Normal, Selected, Disabled) [src/modules/message_list/message_delegate.cc:137-139]().
- **State Management**: The `RenderState` enum defines `StateNormal`, `StateSelected`, and `StateDisabled` to match the application's palette [src/modules/message_list/message_delegate.h:25]().
- **HiDPI Support**: Pixmaps are generated using the current `devicePixelRatio` of the application to ensure sharpness on high-resolution displays [src/modules/message_list/message_delegate.cc:130-141]().
- **Invalidation**: The cache is invalidated and rebuilt only when the application's `QPalette` changes (e.g., switching between light and dark modes) [src/modules/message_list/message_delegate.cc:126-129]().

Sources: [src/modules/message_list/message_delegate.cc:125-153](), [src/modules/message_list/message_delegate.h:44]()

### Painting Pipeline and Layout

The delegate overrides `paint()` to handle two distinct types of columns: standard text columns and the hex data column.

#### Text Rendering (`drawItemText`)
For non-hex columns, the delegate renders standard text with support for eliding and state-aware coloring (Active vs. Inactive messages) [src/modules/message_list/message_delegate.cc:85-98]().

#### Hex Data Rendering (`drawHexData`)
The hex rendering logic performs the following steps for each byte in the `DataRef`:
1.  **Colorization**: If the byte's color in the `colors` array has an alpha channel (ARGB > 0x00FFFFFF), a background rectangle is filled with that color before drawing the hex text [src/modules/message_list/message_delegate.cc:117-120]().
2.  **Grouping**: An 8-byte grouping gap (`kGapWidth`) is applied to improve readability of long CAN FD messages [src/modules/message_list/message_delegate.cc:114]().
3.  **Pixmap Blitting**: The pre-rendered pixmap for the byte value and current state is drawn at the calculated coordinates [src/modules/message_list/message_delegate.cc:121]().

**Hex Layout Logic**
```mermaid
graph LR
    subgraph "Byte Rendering Loop"
        CalcX["Calculate X Position"]
        CheckColor["ARGB > 0?"]
        FillBG["fillRect(ByteColor)"]
        DrawPix["drawPixmap(hex_pixmap_table)"]
    end

    CalcX -->|"i * byte_size.width()"| CalcX
    CalcX -->|"(i >> 3) * kGapWidth"| CheckColor
    CheckColor -->|Yes| FillBG
    CheckColor -->|No| DrawPix
    FillBG --> DrawPix
```
Sources: [src/modules/message_list/message_delegate.cc:100-123](), [src/modules/message_list/message_delegate.h:26]()

### Size Calculation

`MessageDelegate` provides precise size hints to the view to ensure columns are sized correctly for the hex data.

- **`sizeForBytes(int n)`**: Calculates the required width for `n` bytes, including the `h_margin_` and the 8-byte grouping gaps [src/modules/message_list/message_delegate.cc:41-52]().
- **`sizeHint`**: For hex columns, it returns a size based on the message length (clamped between 8 and 64 bytes for layout consistency). For other columns, it falls back to the default `QStyledItemDelegate` implementation [src/modules/message_list/message_delegate.cc:54-61]().

The calculation for gaps is: `num_gaps = (n - 1) / 8` [src/modules/message_list/message_delegate.cc:45]().

Sources: [src/modules/message_list/message_delegate.cc:41-61]()

---

# Page: Message Inspector

# Message Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/streams/socket_can_stream.cc](src/core/streams/socket_can_stream.cc)
- [src/modules/inspector/message_edit.cc](src/modules/inspector/message_edit.cc)
- [src/modules/inspector/message_edit.h](src/modules/inspector/message_edit.h)
- [src/modules/inspector/message_inspector.cc](src/modules/inspector/message_inspector.cc)
- [src/modules/inspector/message_inspector.h](src/modules/inspector/message_inspector.h)
- [src/modules/inspector/message_view.cc](src/modules/inspector/message_view.cc)
- [src/modules/inspector/message_view.h](src/modules/inspector/message_view.h)
- [src/modules/inspector/welcome_widget.cc](src/modules/inspector/welcome_widget.cc)
- [src/modules/inspector/welcome_widget.h](src/modules/inspector/welcome_widget.h)

</details>



The **Message Inspector** is the primary interface for reverse-engineering and analyzing specific CAN messages. It provides a multi-faceted view of a selected message's raw data, its decoded signals, and its historical frequency and value changes. 

The inspector is implemented via the `MessageInspector` class [[src/modules/inspector/message_inspector.h:9-20]()] which acts as a container, switching between a `WelcomeWidget` (when no message is selected) and a `MessageView` (the active inspection panel) [[src/modules/inspector/message_inspector.cc:6-24]()].

### System Architecture

The `MessageView` class coordinates three primary sub-panels organized within a `PanelSplitter` [[src/modules/inspector/message_view.cc:36-54]()]. These sub-panels communicate through a shared `MessageId` and Qt signals to ensure that bit-level selections in one view are reflected in the signal definitions of another.

#### Code-to-Entity Mapping
The following diagram maps the UI components to their underlying C++ implementation classes.

```mermaid
graph TD
    subgraph "MessageInspector (QStackedWidget)"
        A["WelcomeWidget"] -- "No Selection" --> B["MessageInspector"]
        C["MessageView"] -- "Active Selection" --> B
    end

    subgraph "MessageView (Layout Container)"
        D["TabBar"] -- "Message Switching" --> C
        E["BinaryView"] -- "Bit Visualization" --> C
        F["QTabWidget"] -- "Detail Views" --> C
        
        subgraph "Tabs"
            G["SignalEditor"] -- "DBC Editing" --> F
            H["MessageHistory"] -- "Temporal Log" --> F
        end
    end

    B["MessageInspector"] -- "setMessage(MessageId)" --> C
    C -- "updateState()" --> E
    C -- "updateState()" --> G
    C -- "updateState()" --> H
```
**Sources:** [src/modules/inspector/message_inspector.cc:6-24](), [src/modules/inspector/message_view.cc:36-64]()

### Core Components

The Inspector interface is divided into several specialized regions:

#### 1. Navigation and Controls
The top of the panel features a `TabBar` that allows users to keep multiple messages open simultaneously for quick switching [[src/modules/inspector/message_view.cc:18-24]()]. A toolbar provides access to the `MessageEdit` dialog for modifying message metadata such as name, size, and transmitter node [[src/modules/inspector/message_edit.cc:14-57]()].
*   **Heatmap Controls:** A dropdown allows switching the `BinaryModel` between "Live Heatmap" (total flips since start) and "Timeline Heatmap" (flips within the current zoom range) [[src/modules/inspector/message_view.cc:106-116]()].
*   **Orientation Toggle:** Users can switch the layout between vertical and horizontal orientations via `toggleCenterOrientation` [[src/modules/inspector/message_view.cc:119-122]()].

#### 2. Binary View (Top Panel)
The `BinaryView` provides a bit-level visualization of the CAN message payload. It maps raw bytes to an 8x8 grid (for standard 8-byte CAN) or larger for CAN-FD [[src/modules/inspector/binary/binary_view.h:7-7]()]. It highlights signal boundaries and uses heatmaps to indicate data volatility.
*   For details, see [Binary View: Bit-Level Visualization](#5.1).

#### 3. Signal Editor (Tab 1)
The `SignalEditor` is the primary interface for managing DBC signal definitions. It displays a real-time list of decoded values, sparkline previews, and controls for adding, removing, or plotting signals [[src/modules/inspector/signal_editor/signal_editor.h:9-9]()].
*   For details, see [Signal Editor: Viewing and Editing Signals](#5.2).

#### 4. Message History (Tab 2)
The `MessageHistory` panel provides a temporal log of the message. It allows users to see every instance of the message on the bus, with options to view data as raw hex or decoded signal values [[src/modules/inspector/history/message_history.h:8-8]()].
*   For details, see [Message History: Temporal Log View](#5.3).

### Component Interaction

The `MessageView` establishes signal-slot connections to synchronize the sub-panels:
*   **Hovering:** Hovering over a bit in `BinaryView` highlights the corresponding row in the `SignalTreeModel` [[src/modules/inspector/message_view.cc:67-67]()].
*   **Selection:** Clicking a signal in `BinaryView` selects it in the `SignalEditor` [[src/modules/inspector/message_view.cc:68-69]()].
*   **Updates:** When the `StreamManager` receives new snapshots, all sub-models are triggered to update their state [[src/modules/inspector/message_view.cc:75-75]()].

```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant MV as MessageView
    participant BV as BinaryView
    participant SE as SignalEditor
    participant MH as MessageHistory

    SM->>MV: snapshotsUpdated()
    MV->>MV: updateState()
    MV->>BV: refresh/update
    MV->>SE: refresh/update
    MV->>MH: refresh/update
    
    Note over BV, SE: Interaction
    BV->>SE: signalClicked(dbc::Signal*)
    SE->>BV: highlightSignal(dbc::Signal*)
```
**Sources:** [src/modules/inspector/message_view.cc:66-89]()

### Message Metadata Editing
The `MessageEdit` dialog [[src/modules/inspector/message_edit.h:13-29]()] is invoked from the toolbar to modify the `dbc::Msg` properties:
*   **Name:** Validated against existing names on the same bus via `validateName` [[src/modules/inspector/message_edit.cc:59-71]()].
*   **Size:** Adjusts the expected DLC (Data Length Code) for the message [[src/modules/inspector/message_edit.cc:26-28]()].
*   **Transmitter:** Allows selecting or defining the ECU node that sends the message [[src/modules/inspector/message_edit.cc:30-43]()].

**Sources:**
*   `MessageInspector` logic: [src/modules/inspector/message_inspector.cc:1-24]()
*   `MessageView` layout and connections: [src/modules/inspector/message_view.cc:13-90]()
*   `MessageEdit` implementation: [src/modules/inspector/message_edit.cc:14-71]()
*   Toolbar and Controls: [src/modules/inspector/message_view.cc:91-136]()

---

# Page: Binary View: Bit-Level Visualization

# Binary View: Bit-Level Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/inspector/binary/binary_delegate.cc](src/modules/inspector/binary/binary_delegate.cc)
- [src/modules/inspector/binary/binary_delegate.h](src/modules/inspector/binary/binary_delegate.h)
- [src/modules/inspector/binary/binary_model.cc](src/modules/inspector/binary/binary_model.cc)
- [src/modules/inspector/binary/binary_model.h](src/modules/inspector/binary/binary_model.h)
- [src/modules/inspector/binary/binary_view.cc](src/modules/inspector/binary/binary_view.cc)
- [src/modules/inspector/binary/binary_view.h](src/modules/inspector/binary/binary_view.h)
- [src/widgets/panel_splitter.cc](src/widgets/panel_splitter.cc)
- [src/widgets/panel_splitter.h](src/widgets/panel_splitter.h)

</details>



The Binary View is a specialized visualization component within the Message Inspector that provides a bit-level representation of CAN message payloads. It renders data in an 8-column grid (representing bits 0-7) across multiple rows (representing bytes), allowing engineers to observe real-time bit flips, signal boundaries, and overlapping definitions.

### Data Flow and Architecture

The Binary View follows the Model-View-Delegate pattern. `BinaryModel` manages the underlying bit states and signal mappings, `BinaryView` handles user interaction and selection logic, and `MessageBytesDelegate` performs the custom painting for each cell.

#### System Architecture Diagram

```mermaid
graph TD
    subgraph "Data Layer"
        SM["StreamManager"] -- "MessageSnapshot" --> BM["BinaryModel"]
        DM["dbc::Manager"] -- "dbc::Msg / dbc::Signal" --> BM
    end

    subgraph "Logic Layer"
        BM -- "Item Data" --> BD["MessageBytesDelegate"]
        BV["BinaryView"] -- "User Selection" --> BM
        BV -- "Undo Commands" --> US["UndoStack"]
    end

    subgraph "UI Layer"
        BV -- "paint()" --> BD
        BD -- "Render" --> ViewPort["Grid Display"]
    end

    style BM stroke-width:2px
    style BV stroke-width:2px
    style BD stroke-width:2px
```

**Sources:** [src/modules/inspector/binary/binary_model.h:20-61](), [src/modules/inspector/binary/binary_view.h:11-43](), [src/modules/inspector/binary/binary_delegate.h:9-21]()

---

### BinaryModel: Bit-Level State Management

`BinaryModel` (inheriting from `QAbstractTableModel`) organizes CAN data into a grid of `BinaryModel::Item` structures. Each row represents one byte of the CAN message, and the grid contains 9 columns: 8 for individual bits and 1 for the hex representation of the byte [src/modules/inspector/binary/binary_model.h:69-71]().

#### Signal-to-Cell Mapping
Signals are mapped to the grid based on their `start_bit` and `size`. The model calculates the physical grid position using:
*   **Row:** `abs_bit / 8` [src/modules/inspector/binary/binary_model.cc:70]()
*   **Column:** `7 - (abs_bit % 8)` (where Column 0 is Bit 7) [src/modules/inspector/binary/binary_model.cc:71]()

When multiple signals occupy the same bit, the model stores them in a `signal_list` and sorts them by size, prioritizing smaller signals for interaction [src/modules/inspector/binary/binary_model.cc:92-96]().

#### Border Logic
To visualize contiguous signal blocks, the model calculates `Borders` for each cell. A border is drawn only if the neighboring cell does not belong to the same signal(s) [src/modules/inspector/binary/binary_model.cc:108-116](). This logic includes diagonal checks (`top_left`, `bottom_right`, etc.) to support complex signal shapes in the grid [src/modules/inspector/binary/binary_model.cc:118-121]().

**Sources:** [src/modules/inspector/binary/binary_model.cc:66-97](), [src/modules/inspector/binary/binary_model.cc:99-124]()

---

### Heatmap and Bit-Flip Tracking

The Binary View visualizes data activity through color intensity, helping users identify which bits are changing frequently.

#### Intensity Calculation
The heatmap operates in two modes controlled by `heatmap_live_mode` [src/modules/inspector/binary/binary_model.cc:34-37]():
1.  **Live Decay Mode:** Calculates a `decay_factor` based on the current FPS and message frequency. It maintains "heat" for approximately 2 message periods (clamped between 0.5s and 2.0s) [src/modules/inspector/binary/binary_model.cc:165-171]().
2.  **Static Log2 Mode:** When the stream is paused or in non-live mode, it uses a logarithmic scale (`std::log2`) of the total bit-flip counts to prevent high-frequency bits from completely drowning out slower changes [src/modules/inspector/binary/binary_model.cc:183]().

#### Bit-Flip Detection
Bit flips are tracked via XOR operations between consecutive message snapshots. The `MessageState` provides `bit_flips` counts, which the model uses to determine the intensity of the red background highlight [src/modules/inspector/binary/binary_model.cc:173-181]().

**Sources:** [src/modules/inspector/binary/binary_model.cc:145-196](), [src/modules/inspector/binary/binary_model.h:64-67]()

---

### Rendering and Custom Painting

`MessageBytesDelegate` handles the visual representation of bits, hex values, and signal metadata.

| Element | Rendering Logic |
| :--- | :--- |
| **Bit Text** | Cached `QStaticText` ("0" or "1") for performance [src/modules/inspector/binary/binary_delegate.cc:14-15](). |
| **Hex Values** | Rendered in the 9th column using a fixed-width bold font [src/modules/inspector/binary/binary_delegate.cc:11-12](). |
| **Signal Blocks** | Filled with the signal's color (alpha set to 100). Overlapping signals are indicated with a `Dense7Pattern` [src/modules/inspector/binary/binary_delegate.cc:53-55](). |
| **MSB/LSB** | "M" or "L" labels are drawn in the bottom-right of the cell if the bit is the Most Significant or Least Significant bit of a multi-bit signal [src/modules/inspector/binary/binary_delegate.cc:69-72](). |
| **Borders** | Contiguous signal areas are outlined with a darker shade of the signal color [src/modules/inspector/binary/binary_delegate.cc:101-110](). |

#### Cell Interaction Mapping

```mermaid
graph LR
    subgraph "BinaryView Events"
        MP["mousePressEvent"]
        MM["mouseMoveEvent"]
        MR["mouseReleaseEvent"]
    end

    subgraph "Logic"
        ABI["absoluteBitIndex()"]
        CS["calculateSelection()"]
    end

    subgraph "Actions"
        ASC["AddSigCommand"]
        ESC["EditSignalCommand"]
        RSC["RemoveSigCommand"]
    end

    MP --> ABI
    MM --> CS
    MR --> CS
    CS -- "New Signal" --> ASC
    CS -- "Resize" --> ESC
    BV_Shortcuts["'x' / 'Delete'"] --> RSC
```

**Sources:** [src/modules/inspector/binary/binary_delegate.cc:22-73](), [src/modules/inspector/binary/binary_view.cc:117-165](), [src/modules/inspector/binary/binary_view.cc:68-73]()

---

### User Interaction and Shortcuts

`BinaryView` supports complex mouse interactions for defining and modifying signals:
*   **Defining Signals:** Clicking and dragging across bits creates a new signal. The endianness is determined by the `Settings::drag_direction` or the relative movement of the mouse [src/modules/inspector/binary/binary_view.cc:180-195]().
*   **Resizing:** Clicking on an existing MSB or LSB allows the user to drag and resize that signal [src/modules/inspector/binary/binary_view.cc:123-130]().
*   **Keyboard Shortcuts:**
    *   `X`, `Backspace`, `Delete`: Removes the hovered signal [src/modules/inspector/binary/binary_view.cc:68-73]().
    *   `E`: Toggles endianness of the hovered signal [src/modules/inspector/binary/binary_view.cc:76-82]().
    *   `S`: Toggles signedness [src/modules/inspector/binary/binary_view.cc:85-91]().
    *   `C`, `P`, `G`: Opens a telemetry chart for the signal [src/modules/inspector/binary/binary_view.cc:94-96]().

**Sources:** [src/modules/inspector/binary/binary_view.cc:59-97](), [src/modules/inspector/binary/binary_view.cc:180-210]()

---

# Page: Signal Editor: Viewing and Editing Signals

# Signal Editor: Viewing and Editing Signals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/inspector/signal_editor/signal_editor.cc](src/modules/inspector/signal_editor/signal_editor.cc)
- [src/modules/inspector/signal_editor/signal_editor.h](src/modules/inspector/signal_editor/signal_editor.h)
- [src/modules/inspector/signal_editor/signal_tree.cc](src/modules/inspector/signal_editor/signal_tree.cc)
- [src/modules/inspector/signal_editor/signal_tree.h](src/modules/inspector/signal_editor/signal_tree.h)
- [src/modules/inspector/signal_editor/signal_tree_delegate.cc](src/modules/inspector/signal_editor/signal_tree_delegate.cc)
- [src/modules/inspector/signal_editor/signal_tree_delegate.h](src/modules/inspector/signal_editor/signal_tree_delegate.h)
- [src/modules/inspector/signal_editor/signal_tree_model.cc](src/modules/inspector/signal_editor/signal_tree_model.cc)
- [src/modules/inspector/signal_editor/signal_tree_model.h](src/modules/inspector/signal_editor/signal_tree_model.h)
- [src/modules/inspector/signal_editor/value_table_editor.cc](src/modules/inspector/signal_editor/value_table_editor.cc)
- [src/modules/inspector/signal_editor/value_table_editor.h](src/modules/inspector/signal_editor/value_table_editor.h)

</details>



The Signal Editor is the primary interface for inspecting and modifying CAN signals within a selected message. It provides a hierarchical view of signal definitions, real-time value decoding, and historical sparkline visualizations.

## Architecture Overview

The Signal Editor follows a Model-View-Delegate pattern to manage the complexity of real-time CAN data and DBC metadata.

*   **`SignalEditor`**: The top-level container that manages the toolbar, filtering logic, and coordination between the tree and other UI components like charts [src/modules/inspector/signal_editor/signal_editor.cc:14-45]().
*   **`SignalTree`**: A specialized `QTreeView` optimized for performance, handling custom mouse tracking and highlighting [src/modules/inspector/signal_editor/signal_tree.cc:6-21]().
*   **`SignalTreeModel`**: A `QAbstractItemModel` that represents signals as top-level items and their properties (Size, Factor, Offset, etc.) as lazy-loaded children [src/modules/inspector/signal_editor/signal_tree_model.cc:28-38]().
*   **`SignalTreeDelegate`**: Responsible for the custom rendering of sparklines, multiplexer badges, and action buttons (Remove/Plot) [src/modules/inspector/signal_editor/signal_tree_delegate.cc:16-25]().

### Component Interaction Diagram

This diagram maps the high-level Signal Editor features to their underlying code entities.

```mermaid
graph TD
    subgraph "Signal Editor UI"
        Editor["SignalEditor"]
        Tree["SignalTree"]
        Toolbar["Toolbar (Filter/Sparkline Slider)"]
    end

    subgraph "Data & Logic"
        Model["SignalTreeModel"]
        Delegate["SignalTreeDelegate"]
        Spark["Sparkline Engine"]
        Undo["UndoStack"]
    end

    Editor --> Tree
    Tree --> Model
    Tree --> Delegate
    Model --> Spark
    Delegate --> Undo
    Toolbar --> Editor
    
    style Editor stroke-width:2px
    style Model stroke-width:2px
    style Delegate stroke-width:2px
```
Sources: [src/modules/inspector/signal_editor/signal_editor.cc:16-18](), [src/modules/inspector/signal_editor/signal_tree_model.h:12](), [src/modules/inspector/signal_editor/signal_tree_delegate.h:10]()

## Signal Tree Model and Data Flow

The `SignalTreeModel` manages a tree of `SignalTreeModel::Item` objects. Signals are top-level items (`Item::Sig`), while properties are children [src/modules/inspector/signal_editor/signal_tree_model.h:15-55]().

### Viewport-Optimized Updates
To maintain high performance during live streaming, Cabana only updates sparklines for signals currently visible in the viewport.
1.  `SignalEditor::updateState` determines the visible row range using `visibleSignalRange()` [src/modules/inspector/signal_editor/signal_editor.cc:123-126]().
2.  It calls `SignalTreeModel::updateSparklines` for that specific range [src/modules/inspector/signal_editor/signal_editor.cc:131]().
3.  The model uses `QtConcurrent::blockingMap` to update `Sparkline` objects in parallel across multiple threads [src/modules/inspector/signal_editor/signal_tree_model.cc:118-120]().

### Signal Filtering
Filtering is handled via a `DebouncedLineEdit` in the toolbar [src/modules/inspector/signal_editor/signal_editor.cc:53-60](). When the text changes, `SignalTreeModel::setFilter` is called, which triggers a `rebuild()` of the internal item tree, excluding signals that do not match the case-insensitive search [src/modules/inspector/signal_editor/signal_tree_model.cc:132-152]().

## Signal Rendering and Interaction

The `SignalTreeDelegate` handles the complex layout of each signal row, which is divided into two primary columns.

### Column 0: Identity and Multiplexing
*   **Color Label**: A rounded rectangle colored according to the signal's DBC definition, containing the signal's row number [src/modules/inspector/signal_editor/signal_tree_delegate.cc:58-66]().
*   **Multiplexer Badge**: If a signal is a Multiplexor (`M`) or Multiplexed (`m<value>`), a badge is drawn next to the name [src/modules/inspector/signal_editor/signal_tree_delegate.cc:71-87]().

### Column 1: Data and Actions
*   **Sparklines**: Inline history graphs. The width is dynamically calculated based on available space minus the width of the value text and action buttons [src/modules/inspector/signal_editor/signal_editor.cc:128-130]().
*   **Min/Max Details**: When hovering over a signal, the sparkline's range (min/max) is displayed [src/modules/inspector/signal_editor/signal_tree_delegate.cc:119-132]().
*   **Action Buttons**: Two buttons are rendered on the far right:
    *   **Remove**: Pushes a `RemoveSigCommand` to the global `UndoStack` [src/modules/inspector/signal_editor/signal_editor.cc:97-98]().
    *   **Plot**: Emits `showChart` to add the signal to the `ChartsPanel` [src/modules/inspector/signal_editor/signal_editor.cc:99-101]().

### Value Table Editing
Signals with discrete states use a Value Table. Clicking the "Value Table" property opens the `ValueTableEditor` [src/modules/inspector/signal_editor/signal_tree_delegate.cc:154-159](). This dialog allows users to map raw integer values to human-readable descriptions [src/modules/inspector/signal_editor/value_table_editor.cc:33-45]().

## Entity Mapping: Code to UI

| UI Element | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Signal Row** | `SignalTreeModel::Item` | Holds `dbc::Signal` pointer and `Sparkline` instance [src/modules/inspector/signal_editor/signal_tree_model.h:15-55]() |
| **Sparkline Graph** | `Sparkline` | Renders history using `StreamManager` events [src/modules/inspector/signal_editor/signal_tree_model.cc:119]() |
| **Filter Bar** | `DebouncedLineEdit` | Prevents UI lag by delaying rebuild until typing stops [src/modules/inspector/signal_editor/signal_editor.cc:53]() |
| **Multiplex Badge** | `drawNameColumn` | Renders "M" or "mXX" based on `dbc::Signal::Type` [src/modules/inspector/signal_editor/signal_tree_delegate.cc:71]() |
| **Value Table** | `ValueTableEditor` | QTableWidget-based editor for `std::vector<std::pair<double, QString>>` [src/modules/inspector/signal_editor/value_table_editor.h:11]() |

### Logic Flow: Signal Update Cycle

```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant SE as SignalEditor
    participant STM as SignalTreeModel
    participant STD as SignalTreeDelegate

    SM->>SE: updateState(msgs)
    SE->>SE: visibleSignalRange()
    SE->>STM: updateValues(snapshot)
    SE->>STM: updateSparklines(snapshot, start, end, size)
    STM->>STM: QtConcurrent::blockingMap(items)
    STM->>SE: dataChanged()
    SE->>STD: paint()
```
Sources: [src/modules/inspector/signal_editor/signal_editor.cc:116-132](), [src/modules/inspector/signal_editor/signal_tree_model.cc:74-123]()

## Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `updateSparklines` | `signal_tree_model.cc` | Fetches historical CAN events and triggers parallel sparkline rendering [src/modules/inspector/signal_editor/signal_tree_model.cc:74]() |
| `drawDataColumn` | `signal_tree_delegate.cc` | Main painting logic for sparklines, values, and min/max labels [src/modules/inspector/signal_editor/signal_tree_delegate.cc:100]() |
| `createEditor` | `signal_tree_delegate.cc` | Generates property-specific editors (QSpinBox for size, QComboBox for type) [src/modules/inspector/signal_editor/signal_tree_delegate.cc:149]() |
| `handleSave` | `value_table_editor.cc` | Validates and sorts value table entries before committing to DBC [src/modules/inspector/signal_editor/value_table_editor.cc:101]() |

Sources: [src/modules/inspector/signal_editor/signal_tree_model.cc](), [src/modules/inspector/signal_editor/signal_tree_delegate.cc](), [src/modules/inspector/signal_editor/value_table_editor.cc]()

---

# Page: Message History: Temporal Log View

# Message History: Temporal Log View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/inspector/history/history_header.cc](src/modules/inspector/history/history_header.cc)
- [src/modules/inspector/history/history_header.h](src/modules/inspector/history/history_header.h)
- [src/modules/inspector/history/history_model.cc](src/modules/inspector/history/history_model.cc)
- [src/modules/inspector/history/history_model.h](src/modules/inspector/history/history_model.h)
- [src/modules/inspector/history/message_history.cc](src/modules/inspector/history/message_history.cc)
- [src/modules/inspector/history/message_history.h](src/modules/inspector/history/message_history.h)

</details>



The Message History panel provides a chronological log of CAN events for a specific message ID. It supports two primary visualization modes: a decoded **Signal View** for analyzing physical values over time, and a raw **Hex View** for observing bit-level changes with temporal colorization. The component is designed to handle high-frequency live data through a constrained circular buffer while allowing deep historical inspection via an infinite-scroll mechanism.

### System Architecture and Data Flow

The history view is implemented using a standard Qt Model/View architecture, coordinated by the `MessageHistory` class. It interfaces with the `StreamManager` to retrieve historical `CanEvent` data and uses the `dbc::Manager` to decode signals in real-time.

#### Component Interaction Diagram
This diagram shows how `MessageHistory` coordinates data between the stream and the UI.

```mermaid
graph TD
    subgraph "UI Layer"
        MH["MessageHistory (QFrame)"]
        HTV["HistoryTableView (QTableView)"]
        HH["HistoryHeader (QHeaderView)"]
        MD["MessageDelegate"]
    end

    subgraph "Data Layer"
        MHM["MessageHistoryModel (QAbstractTableModel)"]
        LE["LogEntry (struct)"]
    end

    subgraph "Core System"
        SM["StreamManager"]
        AS["AbstractStream"]
        DM["dbc::Manager"]
    end

    MH --> MHM
    HTV --> MHM
    HTV --> MD
    HTV --> HH
    MHM -- "fetchData()" --> AS
    AS -- "events(msg_id)" --> MHM
    MHM -- "parse()" --> DM
    MHM -- "populates" --> LE
```
**Sources:** [src/modules/inspector/history/message_history.h:15-56](), [src/modules/inspector/history/history_model.h:10-65]()

---

### MessageHistoryModel: Temporal Data Management

The `MessageHistoryModel` manages a `std::deque<LogEntry>` representing the temporal log [src/modules/inspector/history/history_model.h:61](). It operates in two distinct states: **Live** and **Paused**.

#### Live vs. Paused Modes
*   **Live Mode:** When the stream is playing, the model maintains a fixed-size buffer defined by `LIVE_VIEW_LIMIT = 500` [src/modules/inspector/history/history_model.cc:10](). As new events arrive via `updateState()`, older events are pruned to maintain performance and prevent UI memory bloat [src/modules/inspector/history/history_model.cc:137-143]().
*   **Paused Mode:** Pruning is disabled. The model enables "Infinite Scroll" by implementing `canFetchMore` and `fetchMore` [src/modules/inspector/history/history_model.cc:119-135](). When the user scrolls to the bottom of the list, the model fetches older batches of events from the `AbstractStream`'s event buffer.

#### Data Acquisition Pipeline
The `fetchData` function is the core logic for populating history [src/modules/inspector/history/history_model.cc:145-189]().

| Step | Action | Implementation Detail |
| :--- | :--- | :--- |
| **1. Search** | Locate starting timestamp | Uses `std::lower_bound` on the stream's event collection [151-152](). |
| **2. Filter** | Server-side signal filtering | If a filter is active, it parses the signal *before* creating a `LogEntry` [164-169](). |
| **3. Batch** | Collect entries | Events are processed in batches (default `batch_size = 50`) to maintain UI responsiveness [159](). |
| **4. Hex Color** | Temporal heatmap | In Hex Mode, `MessageState` calculates byte patterns to determine cell colors [191-204](). |

**Sources:** [src/modules/inspector/history/history_model.cc:10-210](), [src/modules/inspector/history/history_model.h:19-25]()

---

### Display Modes and Rendering

The view supports two modes toggled via `setHexMode` [src/modules/inspector/history/history_model.cc:86-90]().

#### Signal View (Physical Values)
In this mode, columns are dynamically generated based on the signals defined in the DBC for the selected message [src/modules/inspector/history/history_model.cc:51-56]().
*   **Column 0:** Arrival time in seconds (relative to stream start).
*   **Columns 1..N:** Decoded signal values.
*   **Headers:** Headers are colored using the signal's DBC color [src/modules/inspector/history/history_header.cc:25-26]().

#### Hex View (Raw Data)
In Hex Mode, the table simplifies to two columns: Time and Data [src/modules/inspector/history/history_model.cc:77]().
*   The `MessageDelegate` is responsible for rendering the 8-byte hex string [src/modules/inspector/history/message_history.cc:34]().
*   **Temporal Heatmap:** `MessageHistoryModel` uses `MessageState` to track byte changes over time. It assigns colors to bytes based on their transition patterns (Increasing, Decreasing, etc.), providing a visual "DNA" of the message's behavior [src/modules/inspector/history/history_model.cc:198-202]().

**Sources:** [src/modules/inspector/history/history_model.cc:12-30](), [src/modules/inspector/history/history_header.cc:7-41]()

---

### Filtering and Comparison Functors

The toolbar allows users to filter the history log based on signal values. This is implemented using functional comparison functors [src/modules/inspector/history/message_history.cc:123-130]().

```mermaid
graph LR
    subgraph "MessageHistory::filterChanged"
        UI_VAL["value_edit (Text)"]
        UI_OP["comp_box (Index)"]
    end

    subgraph "Functor Map"
        GT["> : std::greater"]
        EQ["= : std::equal_to"]
        NE["!= : lambda"]
        LT["< : std::less"]
    end

    MHM_F["MessageHistoryModel::setFilter"]

    UI_VAL --> MHM_F
    UI_OP --> GT & EQ & NE & LT
    GT & EQ & NE & LT --> MHM_F
```

When `setFilter` is called, the model clears existing entries and re-scans the stream events, applying the selected `std::function<bool(double, double)>` to every candidate event [src/modules/inspector/history/history_model.cc:92-97]().

**Sources:** [src/modules/inspector/history/message_history.cc:119-130](), [src/modules/inspector/history/history_model.cc:164-169]()

---

### Data Export

The `MessageHistory` panel provides a CSV export feature via the `exportToCSV` slot [src/modules/inspector/history/message_history.cc:132-146](). The export logic branches based on the current display mode:
1.  **Hex Mode:** Calls `exportMessagesToCSV`, which exports raw CAN frames (Bus, Address, Data) [src/modules/inspector/history/message_history.cc:141]().
2.  **Signal Mode:** Calls `exportSignalsToCSV`, which exports the decoded physical values for all signals defined in the message [src/modules/inspector/history/message_history.cc:143]().

**Sources:** [src/modules/inspector/history/message_history.cc:132-146](), [src/modules/dbc/export.h]()

---

# Page: Charts Panel

# Charts Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/charts_panel.cc](src/modules/charts/charts_panel.cc)
- [src/modules/charts/charts_panel.h](src/modules/charts/charts_panel.h)
- [src/modules/charts/components/charts_container.cc](src/modules/charts/components/charts_container.cc)
- [src/modules/charts/components/charts_container.h](src/modules/charts/components/charts_container.h)
- [src/modules/charts/components/charts_scroll_area.cc](src/modules/charts/components/charts_scroll_area.cc)
- [src/modules/charts/components/charts_scroll_area.h](src/modules/charts/components/charts_scroll_area.h)
- [src/modules/charts/components/charts_tab_manager.cc](src/modules/charts/components/charts_tab_manager.cc)
- [src/modules/charts/components/charts_tab_manager.h](src/modules/charts/components/charts_tab_manager.h)
- [src/modules/charts/signal_picker.cc](src/modules/charts/signal_picker.cc)
- [src/modules/charts/signal_picker.h](src/modules/charts/signal_picker.h)

</details>



The **Charts Panel** is the primary telemetry visualization system in Cabana. It provides a multi-chart, tabbed interface for plotting CAN signal values over time, synchronized with the global playback timeline. It supports complex layouts, signal merging, and interactive data exploration through zooming and scrubbing.

### Overview of Components

The system is orchestrated by the `ChartsPanel` class, which manages the lifecycle of charts and coordinates their alignment and synchronization.

| Component | Class | Responsibility |
|:---|:---|:---|
| **Main Panel** | `ChartsPanel` | Top-level coordinator for toolbars, tabs, and the scrollable chart area [src/modules/charts/charts_panel.h:19-90](). |
| **Tab Manager** | `ChartsTabManager` | Handles multiple views of charts, allowing users to organize signals into logical groups [src/modules/charts/components/charts_tab_manager.h:10-33](). |
| **Chart Container** | `ChartsContainer` | A grid-based layout engine that manages chart positioning and drag-and-drop interactions [src/modules/charts/components/charts_container.h:11-41](). |
| **Signal Picker** | `SignalPicker` | A dialog for batch-selecting signals from the DBC to add to the panel [src/modules/charts/signal_picker.h:11-38](). |
| **Scroll Area** | `ChartsScrollArea` | Provides a viewport for the charts with specialized auto-scroll behavior during drag operations [src/modules/charts/components/charts_scroll_area.h:6-24](). |

### System Architecture

The following diagram illustrates how the `ChartsPanel` integrates various sub-components to provide a unified visualization experience.

**Charts Panel Component Relationship**
```mermaid
graph TD
    subgraph "ChartsPanel [src/modules/charts/charts_panel.cc]"
        TP["ChartsToolBar"]
        TM["ChartsTabManager"]
        SA["ChartsScrollArea"]
        subgraph "ChartsContainer [src/modules/charts/components/charts_container.cc]"
            GL["QGridLayout"]
            CV1["ChartView 1"]
            CV2["ChartView 2"]
        end
    end

    SM["StreamManager"] -- "signals: snapshotsUpdated, seeking" --> ChartsPanel
    TP -- "signals: rangeChanged, new_plot_btn" --> ChartsPanel
    TM -- "signals: currentTabChanged" --> ChartsPanel
    SA -- "contains" --> ChartsContainer
    GL -- "manages" --> CV1
    GL -- "manages" --> CV2
```
Sources: [src/modules/charts/charts_panel.cc:13-47](), [src/modules/charts/components/charts_container.cc:20-27](), [src/modules/charts/components/charts_tab_manager.cc:5-20]()

### Key Features

#### Tabbed Multi-Chart Layout
The `ChartsTabManager` maintains associations between tabs and lists of `ChartView` objects [src/modules/charts/components/charts_tab_manager.h:21](). While the `ChartsPanel` owns the chart instances, the tab manager controls which charts are currently visible in the `ChartsContainer` [src/modules/charts/components/charts_tab_manager.cc:69-74]().

#### Signal Selection and Management
Users can add signals to the panel individually or via the `SignalPicker` dialog. The `SignalPicker` allows searching for messages and selecting multiple signals to be plotted simultaneously [src/modules/charts/signal_picker.cc:14-57]().
*   **Merge/Split**: Charts can be merged by dragging one `ChartView` onto another. The `ChartsPanel::mergeCharts` logic handles moving `ChartSignal` objects between views [src/modules/charts/charts_panel.h:25]().
*   **Serialization**: The entire chart layout, including signals and tab associations, can be serialized to a `QStringList` for session persistence [src/modules/charts/charts_panel.cc:29-30]().

#### Global Hover and Synchronization
The panel maintains a "global cursor" that synchronizes the hover state across all visible charts.
1.  When the mouse moves over a chart, `updateHoverFromCursor` calculates the corresponding timestamp [src/modules/charts/charts_panel.cc:133-152]().
2.  The `showCursor(time)` signal is emitted, and every `ChartView` is instructed to render its local cursor at that time [src/modules/charts/charts_panel.cc:101-123]().
3.  This ensures that values across different signals can be compared at the exact same millisecond.

#### Drag-and-Drop Interaction
The `ChartsContainer` implements complex drag-and-drop logic to allow reordering and merging.

**Drag-and-Drop State Machine**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Dragging : "dragEnterEvent (MIME: CHART_MIME_TYPE)"
    Dragging --> HoveringChart : "handleDragInteraction"
    HoveringChart --> InsertBefore : "rel_y < 0.2"
    HoveringChart --> Merge : "0.2 <= rel_y <= 0.8"
    HoveringChart --> InsertAfter : "rel_y > 0.8"
    InsertBefore --> Dropped : "dropEvent"
    Merge --> Dropped : "dropEvent"
    InsertAfter --> Dropped : "dropEvent"
    Dropped --> Idle : "emit chartDropped"
    Dragging --> Idle : "dragLeaveEvent"
```
Sources: [src/modules/charts/components/charts_container.cc:77-133]()

### Child Pages

For deeper technical details on the rendering engine and supporting UI components, refer to the following child pages:

*   **[Chart and ChartSignal: Rendering Engine](#6.1)**: Detailed documentation on the `QChart` subclass, OpenGL-accelerated series rendering, dynamic Y-axis scaling, and the `SeriesBounds` segment-tree for fast range queries.
*   **[Sparklines and Tooltips](#6.2)**: Documentation on the `Sparkline` component for inline signal previews and the `TipLabel` system used for cross-chart value display.

Sources: [src/modules/charts/charts_panel.cc:1-100](), [src/modules/charts/charts_panel.h:1-90](), [src/modules/charts/components/charts_container.cc:1-205](), [src/modules/charts/components/charts_tab_manager.cc:1-83](), [src/modules/charts/signal_picker.cc:1-119](), [src/modules/charts/components/charts_scroll_area.cc:1-62]()

---

# Page: Chart and ChartSignal: Rendering Engine

# Chart and ChartSignal: Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/chart.cc](src/modules/charts/chart.cc)
- [src/modules/charts/chart.h](src/modules/charts/chart.h)
- [src/modules/charts/chart_view.cc](src/modules/charts/chart_view.cc)
- [src/modules/charts/chart_view.h](src/modules/charts/chart_view.h)
- [src/modules/charts/components/chart_signal.cc](src/modules/charts/components/chart_signal.cc)
- [src/modules/charts/components/chart_signal.h](src/modules/charts/components/chart_signal.h)
- [src/utils/segment_tree.cc](src/utils/segment_tree.cc)
- [src/utils/segment_tree.h](src/utils/segment_tree.h)
- [src/utils/series_bounds.cc](src/utils/series_bounds.cc)
- [src/utils/series_bounds.h](src/utils/series_bounds.h)

</details>



The Charting engine in Cabana is responsible for the high-performance visualization of telemetry data extracted from CAN messages. It utilizes a custom `QChart` implementation optimized for large datasets, featuring hierarchical range queries for instant Y-axis scaling and OpenGL-accelerated rendering.

## System Architecture and Code Entities

The rendering engine is built on a hierarchy of classes that bridge the gap between raw CAN events and visual series.

### Entity Relationship Diagram

```mermaid
classDiagram
    class ChartView {
        <<QWidget>>
        -Chart* chart_
        -TipLabel* tip_label
        +updatePlot(cur, min, max)
        +drawTimeline(painter)
    }
    class Chart {
        <<QChart>>
        -vector~ChartSignal~ sigs_
        -QValueAxis* axis_x_
        -QValueAxis* axis_y_
        +addSignal(msg_id, sig)
        +alignLayout(left_pos)
        +updateSeriesPoints()
    }
    class ChartSignal {
        -vector~QPointF~ vals
        -SeriesBounds series_bounds
        +prepareData(msg_new_events)
        +updateRange(min_x, max_x)
    }
    class SeriesBounds {
        -vector~vector~BoundsNode~~ levels_
        +addPoint(y)
        +query(l, r, raw)
    }

    ChartView *-- Chart : hosts
    Chart *-- ChartSignal : manages multiple
    ChartSignal *-- SeriesBounds : caches ranges
```
**Sources:** [src/modules/charts/chart_view.h:16-73](), [src/modules/charts/chart.h:12-76](), [src/modules/charts/components/chart_signal.h:17-38](), [src/utils/series_bounds.h:27-41]()

## ChartSignal: Data Preparation and Management

`ChartSignal` acts as the data container and processing unit for a single DBC signal within a chart. It maintains two sets of points: `vals` for standard line/scatter plots and `step_vals` for stair-step visualizations [src/modules/charts/components/chart_signal.h:22-23]().

### Data Flow Pipeline
1. **Event Extraction**: `appendCanEvents` parses `CanEvent` data using `dbc::Signal::parse` and converts monotonic nanoseconds to route seconds [src/modules/charts/components/chart_signal.cc:5-22]().
2. **Hierarchical Indexing**: As points are added, `SeriesBounds::addPoint` updates a multi-level mipmap structure with a branching factor of 8 [src/utils/series_bounds.cc:3-33]().
3. **Range Querying**: When the X-axis (time) changes, `updateRange` performs an $O(\log N)$ query on the `SeriesBounds` tree to find the min/max Y values in the visible window [src/modules/charts/components/chart_signal.cc:63-87]().

**Sources:** [src/modules/charts/components/chart_signal.cc:5-56](), [src/utils/series_bounds.cc:35-64]()

## Rendering and Optimization

Cabana employs several techniques to maintain 60 FPS even with millions of data points.

### Series Types and Point Decimation
The engine supports three primary visualization modes [src/modules/charts/components/chart_signal.h:15]():
*   **Line**: Standard linear interpolation between points.
*   **Step Line**: Horizontal steps followed by vertical jumps, representing discrete state changes.
*   **Scatter**: Individual markers for each data point.

To prevent visual clutter and CPU overhead, `updatePointsVisible` hides individual point markers if the average period between points is less than 15 logical pixels [src/modules/charts/components/chart_signal.cc:89-105]().

### Dynamic Y-Axis Scaling
The Y-axis automatically scales based on the signals currently visible in the viewport. It uses the `getNiceAxisNumbers` utility to calculate "clean" tick intervals (multiples of 1, 2, or 5) [src/modules/charts/components/chart_signal.cc:107-132]().

| Function | Role |
| :--- | :--- |
| `niceNumber` | Rounds a range to the nearest power-of-ten multiple (1, 2, 5, 10) [src/modules/charts/components/chart_signal.cc:117-132](). |
| `calculateValueRange` | Aggregates min/max from all `ChartSignal` objects in the chart [src/modules/charts/chart.cc:486-508](). |
| `updateAxisY` | Applies the calculated "nice" range to the `QValueAxis` [src/modules/charts/chart.cc:448-472](). |

**Sources:** [src/modules/charts/components/chart_signal.cc:107-132](), [src/modules/charts/chart.cc:448-508]()

## Layout Alignment Mechanism

In the `ChartsPanel`, multiple `ChartView` widgets are stacked vertically. To ensure the time axes (X-axis) are perfectly aligned despite varying Y-axis label widths, the `alignLayout` mechanism is used.

### Alignment Logic Flow

```mermaid
graph TD
    A["Chart::updateAxisY()"] -->|Calculates| B["Y-Axis Label Width"]
    B --> C["Signal: axisYLabelWidthChanged(w)"]
    C --> D["ChartsPanel::updateLayout()"]
    D --> E["Find Max Width across all charts"]
    E --> F["Chart::alignLayout(max_w)"]
    F --> G["setPlotArea() with adjusted left margin"]
```

`Chart::alignLayout` manually calculates the geometry of the plot area, legend, and control icons (move/close) to ensure the vertical grid lines of all charts are collinear [src/modules/charts/chart.cc:164-197]().

**Sources:** [src/modules/charts/chart.cc:164-197](), [src/modules/charts/chart.cc:448-484]()

## User Interaction and UI Integration

The `ChartView` class handles high-level mouse events and integrates with the global `StreamManager`.

*   **Scrubbing**: Holding `Shift` while moving the mouse over a chart seeks the log to that timestamp [src/modules/charts/chart_view.cc:186-191]().
*   **Zooming**: A horizontal rubber band allows users to zoom into specific time ranges. This pushes a zoom state to the `ChartsPanel` [src/modules/charts/chart_view.cc:152-167]().
*   **Legend Interaction**: Clicking a legend marker toggles the visibility of the corresponding signal series [src/modules/charts/chart.cc:414-432]().
*   **Tooltips**: The `TipLabel` (implemented in `ChartView::drawForeground`) displays the exact signal values at the current hover position across all aligned charts [src/modules/charts/chart_view.cc:202-218]().

**Sources:** [src/modules/charts/chart_view.cc:135-181](), [src/modules/charts/chart.cc:414-432](), [src/modules/charts/chart_view.cc:183-220]()

---

# Page: Sparklines and Tooltips

# Sparklines and Tooltips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/components/charts_toolbar.cc](src/modules/charts/components/charts_toolbar.cc)
- [src/modules/charts/components/charts_toolbar.h](src/modules/charts/components/charts_toolbar.h)
- [src/modules/charts/sparkline.cc](src/modules/charts/sparkline.cc)
- [src/modules/charts/sparkline.h](src/modules/charts/sparkline.h)
- [src/modules/charts/tiplabel.cc](src/modules/charts/tiplabel.cc)
- [src/modules/charts/tiplabel.h](src/modules/charts/tiplabel.h)
- [src/widgets/common.cc](src/widgets/common.cc)
- [src/widgets/common.h](src/widgets/common.h)

</details>



This page documents the visualization components used for inline signal previews and cross-chart data inspection. The `Sparkline` class provides a high-performance history preview for signals within lists, while the `TipLabel` system enables synchronized tooltips across the charting interface.

## Sparklines

The `Sparkline` component is used in the `SignalEditor` and `MessageList` to provide a real-time, 1D preview of a signal's value over a rolling time window. To maintain high performance during high-frequency CAN updates, it utilizes a custom `RingBuffer` and the M4 downsampling algorithm.

### Data Management and Downsampling

Sparklines maintain a history of parsed signal values in a `RingBuffer` [src/modules/charts/sparkline.h:12-39](). As new CAN events arrive, they are parsed and appended to this buffer [src/modules/charts/sparkline.cc:53-60]().

To render thousands of points into a small widget (typically < 200px wide), the `Sparkline` implements the **M4 Algorithm** [src/modules/charts/sparkline.cc:108-142](). This algorithm reduces high-frequency data into pixel-aligned "buckets." Each bucket tracks four critical values to preserve the visual envelope of the signal:
1. **Entry**: The first value in the pixel column.
2. **Exit**: The last value in the pixel column.
3. **Min**: The minimum value encountered in that time slice.
4. **Max**: The maximum value encountered in that time slice.

### Sparkline Implementation Flow

The following diagram illustrates the data flow from CAN events to the rendered `QImage`.

**Title: Sparkline Rendering Pipeline**
```mermaid
graph TD
    subgraph "Data Ingestion"
        A["CanEventIter (first, last)"] --> B["Signal::parse()"]
        B --> C["RingBuffer history_"]
    end

    subgraph "Processing"
        C --> D["prepareWindow()"]
        D --> E{"Is Flat?"}
        E -- "Yes" --> F["mapFlatPath()"]
        E -- "No" --> G["mapNoisyPath()"]
        G --> H["M4 Bucket Analysis"]
        H --> I["flushBucket()"]
    end

    subgraph "Rendering"
        F --> J["render_pts_"]
        I --> J
        J --> K["QPainter::drawPolyline()"]
        K --> L["QImage image_"]
    end
```
Sources: [src/modules/charts/sparkline.cc:24-46](), [src/modules/charts/sparkline.cc:108-142](), [src/modules/charts/sparkline.h:62-78]()

### Key Functions

| Function | Description |
| :--- | :--- |
| `prepareWindow` | Calculates pixel-to-nanosecond ratios and determines the visible time range [src/modules/charts/sparkline.cc:9-22](). |
| `updateDataPoints` | Iterates through new `CanEvent` objects, parses signal values, and purges data older than the time window [src/modules/charts/sparkline.cc:48-72](). |
| `mapNoisyPath` | Implements M4 downsampling to populate `render_pts_` [src/modules/charts/sparkline.cc:108-142](). |
| `addUniquePoint` | Performs horizontal segment collapsing to reduce the number of vertices sent to the GPU [src/modules/charts/sparkline.cc:163-186](). |
| `render` | Draws the polyline and an endpoint dot onto a `QImage` [src/modules/charts/sparkline.cc:188-206](). |

Sources: [src/modules/charts/sparkline.cc:1-210](), [src/modules/charts/sparkline.h:1-112]()

---

## Tooltips (TipLabel)

The `TipLabel` is a specialized `QLabel` designed for the `ChartView`. Unlike standard `QToolTip`, it is optimized for high-frequency updates and "glass" style transparency, providing a synchronized cursor readout across multiple charts.

### Implementation Details

The `TipLabel` is initialized with specific window flags to ensure it does not interfere with mouse interactions:
* `Qt::ToolTip | Qt::FramelessWindowHint`: Removes window decorations [src/modules/charts/tiplabel.cc:12]().
* `Qt::WA_TransparentForMouseEvents`: Ensures the label does not block clicks intended for the underlying chart [src/modules/charts/tiplabel.cc:16]().
* `Qt::WA_ShowWithoutActivating`: Prevents the tooltip from stealing focus from the main window [src/modules/charts/tiplabel.cc:15]().

### Visual Styling and Theme Integration

The label uses a semi-transparent "Glass" container rendered via `QPainter` in the `paintEvent` [src/modules/charts/tiplabel.cc:70-90](). It dynamically adjusts its color palette based on whether the application is in Light or Dark mode using `utils::isDarkTheme()` [src/modules/charts/tiplabel.cc:50-61]().

**Title: TipLabel Code Entities and Interaction**
```mermaid
classDiagram
    class TipLabel {
        +showText(QPoint, QString, QWidget, QRect)
        #paintEvent(QPaintEvent)
        #updateTheme()
        -QColor bg
        -QColor border
    }
    class ChartView {
        <<external>>
        -TipLabel tip_label
        -mouseMoveEvent()
    }
    class Settings {
        <<singleton>>
        +theme
    }

    ChartView --> TipLabel : updates position/text
    TipLabel ..> Settings : queries theme
```
Sources: [src/modules/charts/tiplabel.h:5-16](), [src/modules/charts/tiplabel.cc:31-48](), [src/modules/charts/tiplabel.cc:50-61]()

### Positioning Logic

The `showText` function calculates the tooltip position relative to the global cursor while ensuring it stays within the chart boundaries [src/modules/charts/tiplabel.cc:31-48](). If the tooltip would overflow the right edge of the chart `rect`, it is automatically flipped to the left side of the cursor [src/modules/charts/tiplabel.cc:42-44]().

Sources: [src/modules/charts/tiplabel.cc:31-48](), [src/modules/charts/tiplabel.h:10]()

---

## Supporting Utilities

### LogSlider
Used in the `ChartsToolBar` to provide logarithmic control over the chart time range [src/modules/charts/components/charts_toolbar.cc:117-125](). This allows for fine-grained control at low time scales (seconds) while still allowing quick navigation to large scales (minutes).
* **Implementation**: Converts linear slider positions to logarithmic values using `std::log10` and `std::pow` [src/widgets/common.cc:36-52]().

### ZoomCommand
A `QUndoCommand` that stores time range states [src/modules/charts/components/charts_toolbar.h:59-68](). When a user zooms in on a chart, a `ZoomCommand` is pushed to the `zoom_undo_stack`, enabling the undo/redo functionality in the toolbar [src/modules/charts/components/charts_toolbar.cc:127-143]().

Sources: [src/widgets/common.cc:36-52](), [src/modules/charts/components/charts_toolbar.cc:117-143](), [src/modules/charts/components/charts_toolbar.h:59-68]()

---

# Page: Video Player

# Video Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/system/stream_manager.cc](src/modules/system/stream_manager.cc)
- [src/modules/video/camera_view.cc](src/modules/video/camera_view.cc)
- [src/modules/video/camera_view.h](src/modules/video/camera_view.h)
- [src/modules/video/playback_view.cc](src/modules/video/playback_view.cc)
- [src/modules/video/playback_view.h](src/modules/video/playback_view.h)
- [src/modules/video/thumbnail_cache.cc](src/modules/video/thumbnail_cache.cc)
- [src/modules/video/thumbnail_cache.h](src/modules/video/thumbnail_cache.h)
- [src/modules/video/time_label.cc](src/modules/video/time_label.cc)
- [src/modules/video/time_label.h](src/modules/video/time_label.h)
- [src/modules/video/timeline_slider.cc](src/modules/video/timeline_slider.cc)
- [src/modules/video/timeline_slider.h](src/modules/video/timeline_slider.h)
- [src/modules/video/video_player.cc](src/modules/video/video_player.cc)
- [src/modules/video/video_player.h](src/modules/video/video_player.h)

</details>



The **Video Player** panel provides a synchronized visual context for CAN data analysis. It integrates multi-camera video playback with the global timeline, allowing users to correlate vehicle maneuvers and safety alerts with raw CAN messages and telemetry charts.

### Overview

The `VideoPlayer` class serves as the top-level container for the playback interface, coordinating the camera views, timeline controls, and synchronization with the `StreamManager`.

```mermaid
graph TD
    subgraph "VideoPlayer [video_player.cc]"
        VP["VideoPlayer"] --> CW["Camera Widget Container"]
        VP --> PC["Playback Controller (Toolbar)"]
        
        CW --> CT["TabBar (Camera Switcher)"]
        CW --> PCV["PlaybackCameraView"]
        CW --> TS["TimelineSlider"]
        
        PC --> TL["TimeLabel"]
        PC --> SD["Speed Dropdown"]
    end

    SM["StreamManager"] -- "signals: seeking, snapshotsUpdated" --> VP
    SM -- "provides" --> RS["ReplayStream"]
    RS -- "manages" --> R["Replay"]
    R -- "provides" --> T["Timeline (Alerts/Events)"]
```
**Sources:** [src/modules/video/video_player.cc:24-60](), [src/modules/video/video_player.h:20-53]()

### Core Components

The Video Player is composed of three primary functional areas:

| Component | Class | Responsibility |
|:---|:---|:---|
| **Camera View** | `PlaybackCameraView` | Renders frames from `VisionIpc` and overlays thumbnails/alerts. |
| **Timeline** | `TimelineSlider` | Visualizes the log duration, engagement states, and handles seeking. |
| **Playback Controls** | `VideoPlayer` (Toolbar) | Manages play/pause, playback speed, and time display. |

#### 1. Playback and Stream Integration
The player is tightly coupled with the `StreamManager` [src/modules/video/video_player.cc:62-70](). It monitors the `ReplayStream` to update UI states (such as the play/pause button icon) and responds to `seeking` signals to ensure the video frames match the current CAN message being inspected. 

Playback speed is controlled via a `QActionGroup` in the `createSpeedDropdown` method, supporting speeds from 0.01x to 5.0x [src/modules/video/video_player.cc:127-148]().

#### 2. Synchronized Timeline
The `TimelineSlider` [src/modules/video/timeline_slider.cc:20-24]() provides a high-level view of the entire log. It uses a `QPixmap` cache to draw colored segments representing different vehicle states (e.g., Engaged, User Flag, Alerts) retrieved from the `Replay` object's timeline [src/modules/video/timeline_slider.cc:90-104]().

For more details on interaction and synchronization, see [Timeline Slider and Playback Controls](#7.1).

#### 3. Multi-Camera Rendering
The `PlaybackCameraView` inherits from `CameraView` to handle OpenGL-based rendering of YUV frames from `VisionIpc` [src/modules/video/camera_view.cc:147-194](). It supports switching between different openpilot camera streams (Road, Wide Road, and Driver) via a `TabBar` [src/modules/video/video_player.cc:150-179]().

For details on the rendering pipeline and the async thumbnail system, see [Camera Views and Thumbnail Cache](#7.2).

### System Data Flow

The following diagram illustrates how video data flows from the underlying `Replay` system into the UI components.

```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant VP as VideoPlayer
    participant TS as TimelineSlider
    participant PCV as PlaybackCameraView
    participant TC as ThumbnailCache

    SM->>VP: streamChanged()
    VP->>TS: setRange(min, max)
    VP->>PCV: setStreamType(VISION_STREAM_ROAD)
    
    Note over TS, TC: User hovers over timeline
    TS->>VP: timeHovered(seconds)
    VP->>PCV: setHoverTime(seconds)
    PCV->>TC: requestThumbnail(seconds, height)
    TC-->>PCV: thumbnailReady(pixmap)
    PCV->>PCV: update() / paintGL()
```
**Sources:** [src/modules/video/video_player.cc:167-179](), [src/modules/video/playback_view.cc:34-62](), [src/modules/video/thumbnail_cache.h:38-41]()

### Child Pages
- [Timeline Slider and Playback Controls](#7.1): Details on the `TimelineSlider` scrubber, engagement state visualization, and playback speed management.
- [Camera Views and Thumbnail Cache](#7.2): Deep dive into `PlaybackCameraView` GL rendering, `VisionIpc` integration, and the `ThumbnailCache` async FFmpeg decoding pipeline.

**Sources:**
- [src/modules/video/video_player.cc:1-118]()
- [src/modules/video/video_player.h:1-53]()
- [src/modules/video/timeline_slider.cc:1-104]()
- [src/modules/video/playback_view.cc:1-106]()
- [src/modules/video/camera_view.cc:147-194]()

---

# Page: Timeline Slider and Playback Controls

# Timeline Slider and Playback Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/system/stream_manager.cc](src/modules/system/stream_manager.cc)
- [src/modules/video/time_label.cc](src/modules/video/time_label.cc)
- [src/modules/video/time_label.h](src/modules/video/time_label.h)
- [src/modules/video/timeline_slider.cc](src/modules/video/timeline_slider.cc)
- [src/modules/video/timeline_slider.h](src/modules/video/timeline_slider.h)
- [src/modules/video/video_player.cc](src/modules/video/video_player.cc)
- [src/modules/video/video_player.h](src/modules/video/video_player.h)

</details>



The `TimelineSlider` and its associated playback controls provide the primary interface for navigating temporal CAN data and synchronized video. This system facilitates seeking, looping, and variable-speed playback while visualizing openpilot-specific events (like engagement states) directly on the timeline.

## TimelineSlider Widget

The `TimelineSlider` [src/modules/video/timeline_slider.h:7]() is a custom `QWidget` that visualizes the progress of the current stream and allows for precise seeking through mouse interactions.

### Rendering and Visualization
The slider uses a cached `QPixmap` (`timeline_cache`) to render the background track, which includes event colorization and segment loading status.

*   **Event Drawing**: It queries the `Replay` object's timeline to draw colored blocks representing different states such as "Engaged", "User Flag", or "Critical Alert" [src/modules/video/timeline_slider.cc:90-104]().
*   **Unloaded Overlay**: For remote routes, segments that have not yet been downloaded/buffered are covered with a semi-transparent overlay [src/modules/video/timeline_slider.cc:106-126]().
*   **Scrubber**: A vertical line with a circular handle indicates the `current_time`. The handle expands slightly when hovered or during a "scrub" (dragging) operation [src/modules/video/timeline_slider.cc:128-143]().

### Interaction Logic
*   **Scrubbing**: When a user clicks the slider, `is_scrubbing` is set to true. If the stream was playing, it is temporarily paused [src/modules/video/timeline_slider.cc:158-167](). Upon release, playback resumes if it was active before the scrub [src/modules/video/timeline_slider.cc:180-190]().
*   **Seeking**: Mouse movement during scrubbing calls `handleMouse`, which triggers `AbstractStream::seekTo` via the `StreamManager` [src/modules/video/timeline_slider.cc:145-156]().
*   **Thumbnails**: Moving the mouse over the slider without clicking updates the `thumbnail_display_time`, emitting `timeHovered` to trigger thumbnail previews in the parent `VideoPlayer` [src/modules/video/timeline_slider.cc:46-61]().

**Sources:** [src/modules/video/timeline_slider.h:1-53](), [src/modules/video/timeline_slider.cc:1-221]()

## Playback Controls

The playback controller is managed by `VideoPlayer` [src/modules/video/video_player.cc:72]() and consists of a horizontal layout of buttons and a time display.

| Control | Implementation | Action |
| :--- | :--- | :--- |
| **Play/Pause** | `play_toggle_btn` | Toggles `StreamManager::stream()->pause()` [src/modules/video/video_player.cc:87-89]() |
| **Seek Back** | `ToolButton` | Seeks current time - 1 second [src/modules/video/video_player.cc:83-85]() |
| **Seek Forward** | `ToolButton` | Seeks current time + 1 second [src/modules/video/video_player.cc:91-93]() |
| **Skip to End** | `skip_to_end_btn` | Resets speed to 1.0x and seeks to `maxSeconds` [src/modules/video/video_player.cc:95-101]() |
| **Loop** | `loop_btn` | Toggles loop state in `VideoPlayer::loopPlaybackClicked` [src/modules/video/video_player.cc:109-110]() |
| **Speed** | `speed_btn` | Dropdown menu for rates 0.01x to 5.0x [src/modules/video/video_player.cc:127-148]() |

### TimeLabel
The `TimeLabel` [src/modules/video/time_label.h:6]() displays the current timestamp and total duration.
*   **Toggle Mode**: Clicking the label toggles between "Elapsed Time" (seconds from start) and "Absolute Time" (UTC based on route start) [src/modules/video/time_label.cc:76-81]().
*   **Formatting**: Uses `utils::formatSeconds` to generate the string representation [src/modules/video/time_label.cc:65-74]().

**Sources:** [src/modules/video/video_player.cc:72-148](), [src/modules/video/time_label.cc:12-82]()

## Data Flow and Synchronization

The synchronization between the UI and the underlying data stream is mediated by the `StreamManager` singleton.

### Playback Synchronization Diagram
This diagram illustrates how a seek action in the `TimelineSlider` propagates through the system and updates the UI components.

```mermaid
sequenceDiagram
    participant TS as "TimelineSlider"
    participant SM as "StreamManager"
    participant AS as "AbstractStream (ReplayStream)"
    participant VP as "VideoPlayer"
    participant TL as "TimeLabel"

    TS->>SM: "stream()->seekTo(time)" [timeline_slider.cc:151]
    SM->>AS: "seekTo(time)"
    AS-->>SM: "emit seeking(time)"
    SM-->>VP: "emit seeking(time)" [video_player.cc:68]
    VP->>TS: "slider->setTime(time)" [video_player.cc:230]
    VP->>TL: "time_label->setTime(time, total)" [video_player.cc:231]
    AS-->>SM: "emit seekedTo(time)"
```

**Sources:** [src/modules/video/video_player.cc:62-70](), [src/modules/system/stream_manager.cc:19-27](), [src/modules/video/timeline_slider.cc:145-156]()

### Component Architecture
The following diagram maps the logical playback entities to their implementation classes.

```mermaid
graph TD
    subgraph "VideoPlayer Class"
        VP_OBJ["VideoPlayer"]
        TS_OBJ["TimelineSlider"]
        TL_OBJ["TimeLabel"]
        SB_OBJ["speed_btn (QToolButton)"]
    end

    subgraph "Stream Logic"
        SM_S["StreamManager::instance()"]
        AS_S["AbstractStream"]
    end

    VP_OBJ --> TS_OBJ
    VP_OBJ --> TL_OBJ
    VP_OBJ --> SB_OBJ

    TS_OBJ -- "seekTo" --> SM_S
    SB_OBJ -- "setSpeed" --> SM_S
    SM_S -- "proxies signals" --> AS_S
    AS_S -- "seeking / snapshotsUpdated" --> VP_OBJ
```

**Sources:** [src/modules/video/video_player.h:20-53](), [src/modules/video/timeline_slider.h:7-52](), [src/modules/system/stream_manager.h:1-43]()

## Key Functions

### TimelineSlider::setTime
[src/modules/video/timeline_slider.cc:34-44]()
Updates the internal `current_time` and triggers a partial repaint of the scrubber area. It includes an optimization to ignore updates while the user is actively scrubbing to prevent "fighting" between the stream's clock and the user's mouse position.

### VideoPlayer::setupConnections
[src/modules/video/video_player.cc:62-70]()
Wires the `StreamManager` signals to the UI:
*   `streamChanged`: Resets the UI state for a new route.
*   `paused`/`resume`: Updates the play/pause button icon.
*   `seeking`/`snapshotsUpdated`: Triggers `updateState()` to refresh the slider and time label positions.

### TimelineSlider::updateCache
[src/modules/video/timeline_slider.cc:205-208]()
Invalidates the background `QPixmap`. This is called when the route segments are merged or when the system theme changes (detected via `changeEvent` [src/modules/video/timeline_slider.cc:192-197]()), ensuring the timeline colors match the current UI palette.

**Sources:** [src/modules/video/video_player.cc:62-70](), [src/modules/video/timeline_slider.cc:34-44](), [src/modules/video/timeline_slider.cc:205-208]()

---

# Page: Camera Views and Thumbnail Cache

# Camera Views and Thumbnail Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/video/camera_view.cc](src/modules/video/camera_view.cc)
- [src/modules/video/camera_view.h](src/modules/video/camera_view.h)
- [src/modules/video/playback_view.cc](src/modules/video/playback_view.cc)
- [src/modules/video/playback_view.h](src/modules/video/playback_view.h)
- [src/modules/video/thumbnail_cache.cc](src/modules/video/thumbnail_cache.cc)
- [src/modules/video/thumbnail_cache.h](src/modules/video/thumbnail_cache.h)

</details>



The Video Player subsystem in Cabana provides synchronized playback of vehicle camera streams alongside CAN data. It manages high-performance YUV frame rendering via OpenGL and an asynchronous thumbnail generation pipeline for timeline scrubbing and hover previews.

## Camera View Hierarchy

Cabana uses a tiered class structure to handle camera rendering. The base class, `CameraView`, provides the raw VisionIPC (VIPC) integration and OpenGL rendering logic, while `PlaybackCameraView` extends this with UI-specific overlays like thumbnails and alerts.

### CameraView: VIPC and OpenGL Rendering
`CameraView` is a `QOpenGLWidget` that manages a connection to a `VisionIpcClient` in a dedicated background thread [src/modules/video/camera_view.cc:50-59]().

*   **VIPC Threading**: The `vipcThread()` function runs in a loop, connecting to the specified VisionIPC stream (e.g., "roadCamera", "wideRoadCamera", or "driverCamera") [src/modules/video/camera_view.cc:209-216](). It receives frames and emits `vipcThreadFrameReceived` to trigger a repaint on the GUI thread [src/modules/video/camera_view.cc:237-240]().
*   **Shader Pipeline**: Rendering is performed using a custom GLSL shader that converts YUV420 data to RGB directly on the GPU [src/modules/video/camera_view.cc:28-46](). The `paintGL()` method scales the frame to maintain the correct aspect ratio within the widget [src/modules/video/camera_view.cc:154-158]().
*   **Multi-Camera Support**: It tracks available streams and allows switching via `setStreamType()` [src/modules/video/camera_view.h:22-23]().

### PlaybackCameraView: Overlays and Interaction
`PlaybackCameraView` adds Cabana-specific features to the raw camera stream [src/modules/video/playback_view.cc:17-27]().

*   **Alert Overlays**: It queries the `Replay` object for alerts (e.g., "Engaged", "User Bookmark", "Alert Warning") occurring at the current playback or hover time and renders them as colored banners [src/modules/video/playback_view.cc:104-106]().
*   **Playback State**: Displays a "PAUSED" indicator or a "No Video" icon when appropriate [src/modules/video/playback_view.cc:108-123]().
*   **Hover Integration**: Responds to timeline hover events by requesting thumbnails for specific timestamps [src/modules/video/playback_view.cc:34-62]().

**Sources:** [src/modules/video/camera_view.h:15-61](), [src/modules/video/camera_view.cc:1-240](), [src/modules/video/playback_view.h:24-60](), [src/modules/video/playback_view.cc:1-180]().

---

## Thumbnail Generation Pipeline

The `ThumbnailCache` provides an asynchronous, on-demand service for generating small preview images. This is used by the `TimelineSlider` to show what the vehicle saw at a specific point in time without seeking the main playback decoder.

### KeyframeDecoder
The `KeyframeDecoder` is a specialized FFmpeg pipeline optimized for speed. It sets `codec_ctx_->skip_frame = AVDISCARD_NONKEY` to ignore all non-keyframes during the decode process [src/modules/video/thumbnail_cache.cc:82-83](). This allows it to jump to a specific byte position in a video segment and instantly produce a frame [src/modules/video/thumbnail_cache.cc:133-140]().

### Cache Logic and Worker Thread
`ThumbnailCache` lives on its own `QThread` to prevent GUI stutters during heavy decoding [src/modules/video/thumbnail_cache.h:60]().

1.  **Request Coalescing**: Rapid hover movements are managed via an atomic `latest_token_`. Only the most recent request is processed; older pending requests are dropped to reduce CPU churn [src/modules/video/thumbnail_cache.h:25-26]().
2.  **LRU Caching**: It maintains two levels of LRU (Least Recently Used) caches:
    *   **Decoders**: Up to 4 `KeyframeDecoder` instances (one per 60-second segment) are kept open [src/modules/video/thumbnail_cache.h:68]().
    *   **Pixmaps**: Up to 256 generated `QPixmap` objects are cached, keyed by segment number, keyframe index, and target height [src/modules/video/thumbnail_cache.h:86-88]().
3.  **Path Resolution**: It mirrors the playback logic to find local cached video files using `cacheFilePath` [src/modules/video/thumbnail_cache.cc:42-53]().

### Thumbnail Request Flow
The following diagram illustrates the flow from a user hovering over the timeline to a thumbnail being rendered.

**Thumbnail Request Sequence**
```mermaid
sequenceDiagram
    participant TS as TimelineSlider
    participant PCV as PlaybackCameraView
    participant TC as ThumbnailCache
    participant KD as KeyframeDecoder

    TS->>PCV: setHoverTime(seconds)
    PCV->>PCV: Start hover_debounce_ (80ms)
    Note over PCV: Debounce expires
    PCV->>TC: requestThumbnail(seconds, height)
    TC->>TC: handleRequest(token, seconds)
    TC->>KD: decodeNearestKeyframe(seconds_in_segment)
    KD->>KD: avformat_seek_file(byte_pos)
    KD->>KD: avcodec_receive_frame()
    KD-->>TC: QImage (RGB)
    TC->>TC: cachePixmap()
    TC-->>PCV: thumbnailReady(seconds, pixmap)
    PCV->>PCV: update()
    PCV->>PCV: paintGL() -> drawThumbnail()
```

**Sources:** [src/modules/video/thumbnail_cache.h:18-89](), [src/modules/video/thumbnail_cache.cc:57-199](), [src/modules/video/playback_view.cc:64-83]().

---

## Technical Data Flow

This diagram maps the high-level camera systems to the specific classes and data structures that handle the video pipeline.

**Camera System Entity Mapping**
```mermaid
graph TD
    subgraph "Video Input Space"
        VIPC["VisionIPC Streams"]
        SEG["Route Segments (.hevc / .ts)"]
    end

    subgraph "Code Entity Space"
        CV["CameraView (Base)"]
        PCV["PlaybackCameraView (Derived)"]
        TC["ThumbnailCache"]
        KD["KeyframeDecoder"]
        RS["ReplayStream"]
    end

    subgraph "Data Structures"
        VB["VisionBuf (YUV)"]
        QP["QPixmap (RGB Cache)"]
        TE["Timeline::Entry (Alerts)"]
    end

    VIPC -- "vipcThread()" --> CV
    CV -- "current_frame_" --> VB
    SEG -- "av_read_frame()" --> KD
    KD -- "frameToImage()" --> TC
    TC -- "pixmap_cache_" --> QP
    RS -- "getReplay()" --> PCV
    PCV -- "findAlertAtTime()" --> TE
    
    PCV -- "inherits" --> CV
    PCV -- "manages" --> TC
    TC -- "owns" --> KD
```

### Key Functions and Classes

| Entity | Role | Key File |
| :--- | :--- | :--- |
| `CameraView` | Manages raw GL context and VIPC client thread. | [src/modules/video/camera_view.cc]() |
| `PlaybackCameraView` | Handles UI logic, alerts, and thumbnail display. | [src/modules/video/playback_view.cc]() |
| `ThumbnailCache` | Async worker for generating and caching thumbnails. | [src/modules/video/thumbnail_cache.cc]() |
| `KeyframeDecoder` | Low-level FFmpeg wrapper for keyframe-only decoding. | [src/modules/video/thumbnail_cache.cc:62]() |
| `vipcThread` | Dedicated thread for VisionIPC message processing. | [src/modules/video/camera_view.cc:209]() |
| `paintGL` | OpenGL entry point for YUV->RGB rendering. | [src/modules/video/camera_view.cc:147]() |

**Sources:** [src/modules/video/camera_view.h:15-61](), [src/modules/video/playback_view.h:24-60](), [src/modules/video/thumbnail_cache.h:29-89]().

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/findsignal.cc](src/tools/findsignal.cc)
- [src/tools/findsignal.h](src/tools/findsignal.h)
- [src/tools/findsimilarbits.h](src/tools/findsimilarbits.h)

</details>



The Analysis Tools in Cabana provide specialized interfaces for discovering and reverse-engineering signals within the CAN bus traffic. While the **Message Inspector** allows for deep dives into specific known or suspected messages, these tools allow users to scan across the entire bus (or specific subsets) to find patterns, correlations, and values that match real-world vehicle behaviors.

These tools are primarily implemented as standalone dialogs accessible via the main application menu:
*   `FindSignalDlg`: Used for iterative filtering of potential signals based on value changes.
*   `FindSimilarBitsDlg`: Used for identifying bit-level correlations between different CAN messages.

### Discovery Workflow

The discovery process typically involves observing a physical change in the vehicle (e.g., pressing a button, changing a temperature setting) and using these tools to isolate which bits in which messages represent that physical state.

#### Analysis Tools Relationship
The following diagram illustrates how the analysis tools interface with the core data streams and the UI.

```mermaid
graph TD
    subgraph "UI Layer"
        FS["FindSignalDlg [src/tools/findsignal.h]"]
        FSB["FindSimilarBitsDlg [src/tools/findsimilarbits.h]"]
    end

    subgraph "Data & Logic"
        FSM["FindSignalModel [src/tools/findsignal.cc]"]
        SM["StreamManager [src/modules/system/stream_manager.h]"]
        AS["AbstractStream [src/modules/system/abstract_stream.h]"]
    end

    FS --> FSM
    FSM -- "queries" --> SM
    SM -- "manages" --> AS
    FSB -- "iterates events" --> AS
    
    FS -- "openMessage()" --> MW["MainWindow"]
    FSB -- "openMessage()" --> MW
```
**Sources:** [src/tools/findsignal.h:46-71](), [src/tools/findsimilarbits.h:11-34](), [src/tools/findsignal.cc:56-94]()

---

## Find Signal Tool

The **Find Signal** tool is an iterative scanner designed to find a needle in a haystack. It works by generating a massive list of hypothetical signals (based on user-defined size and endianness) and then "whittling down" the candidates through successive scans.

For example, a user might:
1.  **First Scan:** Look for all 8-bit signals that currently have a value of `1`.
2.  **Physical Action:** Press a button on the vehicle.
3.  **Next Scan:** Filter the previous results for signals that have now changed to `0`.

### Key Components
*   **`FindSignalModel`**: Manages the state of the search, including the `histories` list which allows for undoing a scan step if a filter was too aggressive [src/tools/findsignal.h:20-44]().
*   **`SearchSignal`**: A temporary structure representing a candidate signal, its current value, and its previous value for delta calculation [src/tools/findsignal.h:22-28]().
*   **Comparison Engine**: Supports absolute comparisons (Equal, Greater Than, Between) and relative comparisons (Increased, Decreased, Changed) [src/tools/findsignal.cc:174-188]().

For details, see [Find Signal Tool](#8.1).

**Sources:** [src/tools/findsignal.cc:16-51](), [src/tools/findsignal.h:20-44]()

---

## Find Similar Bits Tool

The **Find Similar Bits** tool is used to find correlations between a known bit and other bits across the entire CAN bus. This is particularly useful for discovering "echo" messages or signals that are logically linked but reside in different CAN IDs.

### Technical Logic
The tool operates on a mismatch percentage basis. Given a "source" bit (Bus, Address, Byte, and Bit index), it compares the state of that bit against every other bit in every other message at the same points in time [src/tools/findsimilarbits.h:25-26]().

| Feature | Description |
| :--- | :--- |
| **Source Selection** | Define the reference bit to compare against. |
| **Comparison Mode** | Search for bits that are either `Equal` or `Not Equal` (inverted logic). |
| **Mismatch %** | Calculates how often the target bit fails to match the source bit. |
| **Min Message Count** | Filters out infrequent messages to reduce noise. |

For details, see [Find Similar Bits Tool](#8.2).

**Sources:** [src/tools/findsimilarbits.h:11-35]()

---

## Tool Integration

Both tools are integrated into the Cabana ecosystem via signals. When a promising signal or message is found in either dialog, the `openMessage(const MessageId& id)` signal is emitted [src/tools/findsignal.h:52](), [src/tools/findsimilarbits.h:18](). This causes the `MainWindow` to navigate to the selected message in the **Message Inspector**, allowing the user to immediately begin formalizing the discovery into a DBC signal definition.

### Signal/Code Entity Mapping

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| Signal Discovery Model | `FindSignalModel` | [src/tools/findsignal.h:20]() |
| Signal Discovery Dialog | `FindSignalDlg` | [src/tools/findsignal.h:46]() |
| Bit Correlation Dialog | `FindSimilarBitsDlg` | [src/tools/findsimilarbits.h:11]() |
| Correlation Result | `mismatched_struct` | [src/tools/findsimilarbits.h:21]() |

**Sources:** [src/tools/findsignal.h:1-72](), [src/tools/findsimilarbits.h:1-35]()

---

# Page: Find Signal Tool

# Find Signal Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/findsignal.cc](src/tools/findsignal.cc)
- [src/tools/findsignal.h](src/tools/findsignal.h)

</details>



The Find Signal tool is a specialized reverse-engineering utility designed to discover unknown signals within CAN traffic by scanning message payloads for specific numerical behaviors. It allows users to filter the entire CAN bus based on signal properties (size, endianness, sign) and search for values that match exact thresholds or relative changes (increased, decreased, changed) over time.

## Overview and Purpose

The tool operates by generating a large set of "candidate signals" across all messages on the bus and then iteratively narrowing them down through successive scans. It supports temporal analysis by comparing signal values at different timestamps within the loaded route.

### Key Capabilities
*   **Brute-Force Scanning**: Scans every possible bit position for signals of a specified bit length.
*   **Temporal Comparison**: Compares the current value of a candidate signal against its value at a previous "Scan At" time.
*   **Delta Tracking**: Displays the difference ($\Delta$) between consecutive scans with color-coded indicators (green for increase, red for decrease).
*   **Undo/Redo History**: Maintains a history of scan results, allowing users to revert a filtering step if they over-constrained the search.

Sources: [src/tools/findsignal.h:20-44](), [src/tools/findsignal.cc:18-43]()

## Architecture and Data Flow

The Find Signal tool is implemented using a Model-View architecture, where `FindSignalModel` manages the signal candidates and `FindSignalDlg` handles the user interface and scan parameters.

### FindSignalModel
The model manages a list of `SearchSignal` structures. Each structure represents a hypothetical signal at a specific message ID and bit position.

| Entity | Role |
| :--- | :--- |
| `SearchSignal` | Stores the `MessageId`, `dbc::Signal` definition, and the `value` / `prev_value` captured during scans. |
| `initial_signals` | The base set of all possible signals generated during the "First Scan". |
| `histories` | A stack of signal lists representing each successive refinement step. |
| `filtered_signals` | The current active set of signals displayed in the `QTableView`. |

### Natural Language to Code Entity Mapping: Scan Process

This diagram bridges the user's intent (finding a signal) to the internal class operations.

```mermaid
graph TD
    User["User: 'Find signal that increased'"] --> Dlg["FindSignalDlg::search()"]
    Dlg --> Params["Extract UI: bus_edit, address_edit, min_size, etc."]
    Params --> FirstScan{Is Histories Empty?}
    
    FirstScan -- "Yes" --> Init["FindSignalDlg::setInitialSignals()"]
    Init --> Gen["Generate all bit permutations for bus/address"]
    Gen --> ModelSearch["FindSignalModel::search()"]
    
    FirstScan -- "No" --> ModelSearch
    ModelSearch --> Comp["QtConcurrent::blockingMap()"]
    Comp --> Eval["FindSignalModel::search() lambda"]
    Eval --> GetEvent["StreamManager::events(id)"]
    GetEvent --> Value["dbc::Signal::toPhysical()"]
    Value --> Filter["Apply Comparison Predicate (cmp)"]
    
    Filter --> History["FindSignalModel::histories.push_back()"]
    History --> View["FindSignalModel::data() -> QTableView"]
```
Sources: [src/tools/findsignal.h:22-44](), [src/tools/findsignal.cc:56-94](), [src/tools/findsignal.cc:116-172]()

## Implementation Details

### Signal Generation and Search
The search process is triggered in `FindSignalDlg::search()` [src/tools/findsignal.cc:203-239]().

1.  **Initial Population**: If it is the first scan, `setInitialSignals` is called. It iterates through all messages in the `StreamManager`, creates `dbc::Signal` objects for every possible start bit (0-63) given the user's size constraints, and calculates their initial values [src/tools/findsignal.cc:257-302]().
2.  **Comparison Logic**: The user selects a comparison mode from `compare_cb`. These modes are mapped to lambda functions passed to `FindSignalModel::search` [src/tools/findsignal.cc:213-233]().
3.  **Parallel Processing**: To maintain performance across large datasets, the model uses `QtConcurrent::blockingMap` to evaluate candidates in parallel [src/tools/findsignal.cc:71-84](). It uses `std::ranges::upper_bound` on the `CanEvent` timeline to find the exact message data at the requested `scan_ns` timestamp [src/tools/findsignal.cc:73-76]().

### UI Components and Constraints
The `FindSignalDlg` provides several filtering groups to narrow the search space:

*   **Message Group**: Filters by Bus and Address (comma-separated hex) [src/tools/findsignal.cc:122-127]().
*   **Signal Properties**: Defines the physical representation, including bit size (1-64), endianness, and signedness [src/tools/findsignal.cc:142-154]().
*   **Factor and Offset**: Allows searching for signals that might be scaled (e.g., searching for "50.0" when the raw CAN value is "500" with a 0.1 factor) [src/tools/findsignal.cc:155-156]().

### Search History and Undo
The tool supports an undo mechanism to recover from overly restrictive search criteria.

```mermaid
sequenceDiagram
    participant UI as FindSignalDlg
    participant M as FindSignalModel
    participant H as histories: QList<QList<SearchSignal>>

    Note over UI, H: User performs 2nd Scan
    UI->>M: search(timestamp, predicate)
    M->>M: filter filtered_signals
    M->>H: push_back(new_results)
    
    Note over UI, H: User clicks 'Undo'
    UI->>M: undo()
    M->>H: pop_back()
    M->>M: filtered_signals = histories.back()
    M-->>UI: endResetModel()
```
Sources: [src/tools/findsignal.cc:96-104](), [src/tools/findsignal.h:43-43]()

## Data Visualization

The `FindSignalModel` presents data in five columns, providing context for the discovered candidates:

| Column | Data Source | Logic |
| :--- | :--- | :--- |
| **Message** | `s.id.toString()` | Displays the Bus and Hex Address. |
| **Signal** | `s.sig` | Displays `start_bit | size` and [Endian/Sign] (e.g., `8|16 [LU]`). |
| **Prev Value** | `s.prev_value` | The value from the previous scan step. |
| **Value** | `s.value` | The value at the current scan timestamp. |
| **Δ (Delta)** | `s.value - s.prev_value` | The numerical change between scans. |

The `data()` function applies a `Qt::ForegroundRole` to the Delta column, coloring positive changes green (`0x22c55e`) and negative changes red (`0xef4444`) [src/tools/findsignal.cc:45-49]().

Sources: [src/tools/findsignal.cc:18-51](), [src/tools/findsignal.h:31-36]()

---

# Page: Find Similar Bits Tool

# Find Similar Bits Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/streams/live_stream.cc](src/core/streams/live_stream.cc)
- [src/core/streams/live_stream.h](src/core/streams/live_stream.h)
- [src/core/streams/replay_stream.cc](src/core/streams/replay_stream.cc)
- [src/core/streams/replay_stream.h](src/core/streams/replay_stream.h)
- [src/tools/findsimilarbits.cc](src/tools/findsimilarbits.cc)
- [src/tools/findsimilarbits.h](src/tools/findsimilarbits.h)

</details>



The **Find Similar Bits** tool is a diagnostic utility in Cabana designed for reverse-engineering CAN bus data by identifying correlations between specific bits across different messages. It allows users to select a "source" bit and scan the entire message history for other bits that behave identically (or oppositely), helping to identify related signals like status flags, steering directions, or synchronized state transitions that are mirrored across multiple ECUs.

### System Overview and Data Flow

The tool operates by performing a linear scan over all cached CAN events provided by the `StreamManager`. It calculates a mismatch percentage for every bit in every message on a target bus compared to the reference bit.

#### Data Flow Diagram
```mermaid
graph TD
    subgraph "Input Selection (FindSimilarBitsDlg)"
        A["src_bus_combo"] -- "Bus ID" --> E["calcBits()"]
        B["msg_cb"] -- "Address" --> E
        C["byte_idx_sb / bit_idx_sb"] -- "Bit Location" --> E
        D["find_bus_combo"] -- "Target Bus" --> E
    end

    subgraph "Core Logic"
        E["FindSimilarBitsDlg::calcBits"]
        F["StreamManager::stream()"] -- "allEvents()" --> E
        G["Bit Correlation Loop"] -- "XOR comparison" --> H["mismatched_struct"]
    end

    subgraph "Results View"
        H --> I["QTableWidget"]
        I -- "Double Click" --> J["emit openMessage(MessageId)"]
    end
```
**Sources:** [src/tools/findsimilarbits.cc:16-95](), [src/tools/findsimilarbits.cc:119-147]()

### Correlation Analysis Logic

The core analysis is implemented in `FindSimilarBitsDlg::calcBits`. This function iterates through all events in the current stream to find correlations.

1.  **Reference Bit Tracking**: As the function iterates through `allEvents()`, it tracks the most recent state of the user-selected reference bit from the source message [src/tools/findsimilarbits.cc:126-130]().
2.  **Comparison**: For every message received on the target bus (`find_bus`), it compares the current state of every bit in that message against the last known state of the reference bit [src/tools/findsimilarbits.cc:137-145]().
3.  **Mismatch Calculation**: 
    *   If "Equal" is selected, a mismatch is counted if the bits differ [src/tools/findsimilarbits.cc:143-143]().
    *   If "Not Equal" is selected, a mismatch is counted if the bits are the same [src/tools/findsimilarbits.cc:143-143]().
4.  **Filtering**: Results are filtered by a `min_msgs_cnt` to ensure statistical significance and only bits with a mismatch percentage lower than 50% are returned [src/tools/findsimilarbits.cc:152-159]().

#### Mismatch Data Structure
The results are stored in a `mismatched_struct` before being displayed in the UI:
| Field | Type | Description |
| :--- | :--- | :--- |
| `address` | `uint32_t` | CAN ID of the correlated message. |
| `byte_idx` | `uint32_t` | Byte position (0-63). |
| `bit_idx` | `uint32_t` | Bit position (0-7). |
| `mismatches` | `uint32_t` | Count of events where the correlation failed. |
| `total` | `uint32_t` | Total occurrences of this message. |
| `perc` | `float` | Percentage of mismatches relative to total count. |

**Sources:** [src/tools/findsimilarbits.h:21-26](), [src/tools/findsimilarbits.cc:149-163]()

### Implementation Details

#### UI Components
The dialog (`FindSimilarBitsDlg`) inherits from `QDialog` and uses a grid layout to organize source and target parameters.

*   **Message Selection**: The `msg_cb` (QComboBox) is populated using `GetDBC()->getMessages(-1)`, which retrieves all known messages from the current DBC files [src/tools/findsimilarbits.cc:33-35]().
*   **Bus Selection**: Bus IDs are populated from `StreamManager::stream()->sources()`, ensuring only active buses are available for selection [src/tools/findsimilarbits.cc:25-29]().
*   **Results Table**: A `QTableWidget` displays the correlation data. Double-clicking a row triggers the `openMessage` signal, which `MainWindow` uses to navigate the Message Inspector to that specific `MessageId` [src/tools/findsimilarbits.cc:88-94]().

#### Class Interaction Diagram
```mermaid
classDiagram
    class FindSimilarBitsDlg {
        -QTableWidget* table
        -QComboBox* msg_cb
        -calcBits(bus, address, byte, bit, ...)
        -find()
        +openMessage(MessageId)
    }
    class StreamManager {
        <<singleton>>
        +stream() AbstractStream*
    }
    class AbstractStream {
        <<abstract>>
        +allEvents() vector~CanEvent*~
    }
    class DBCManager {
        +getMessages(bus)
    }

    FindSimilarBitsDlg ..> StreamManager : "Accesses CAN history"
    FindSimilarBitsDlg ..> DBCManager : "Populates message names"
    StreamManager --> AbstractStream : "Manages"
```
**Sources:** [src/tools/findsimilarbits.h:11-34](), [src/tools/findsimilarbits.cc:16-53]()

### Use Cases

1.  **Identifying Steering Direction**: If a known steering angle signal exists, this tool can find bits in other messages that toggle exactly when the steering wheel crosses the center point.
2.  **State Synchronization**: Finding status bits (like "Brake Pressed") that are broadcast by the Brake Control Module and echoed by the Powertrain Control Module.
3.  **Counter-Phase Signals**: Using the "Equal: No" option to find signals that are logically inverted versions of each other (e.g., an "Idle" bit vs an "Active" bit).

**Sources:** [src/tools/findsimilarbits.cc:60-62](), [src/tools/findsimilarbits.cc:103-103]()

---

# Page: Shared Widgets and Utilities

# Shared Widgets and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/components/charts_toolbar.cc](src/modules/charts/components/charts_toolbar.cc)
- [src/modules/charts/components/charts_toolbar.h](src/modules/charts/components/charts_toolbar.h)
- [src/utils/util.cc](src/utils/util.cc)
- [src/utils/util.h](src/utils/util.h)
- [src/widgets/common.cc](src/widgets/common.cc)
- [src/widgets/common.h](src/widgets/common.h)

</details>



The Cabana codebase relies on a foundational layer of reusable UI components and low-level utility classes to ensure visual consistency and high-performance data processing. These tools abstract common tasks such as theme management, SVG icon rendering, temporal data indexing, and specialized input handling.

### UI Widget Library

Cabana extends the standard Qt widget set with specialized components tailored for CAN data visualization. These range from simple layout helpers like `createVLine` [src/widgets/common.cc:67-74]() to complex interactive elements like the `LogSlider` [src/widgets/common.h:18-30](), which provides logarithmic scaling for time-range adjustments in the charts.

The UI library also includes:
*   **ToolButton**: A customized button used extensively in toolbars (e.g., `ChartsToolBar` [src/modules/charts/components/charts_toolbar.cc:37-52]()) to provide consistent styling and instant-popup menu behavior.
*   **TabBar**: A specialized `QTabBar` that integrates close buttons directly into tabs [src/widgets/common.cc:13-22]().
*   **ElidedLabel**: A `QLabel` subclass that automatically elides text to fit available width [src/widgets/common.cc:56-65]().

For details on the full toolkit including validators and painting utilities, see [UI Widget Library](#9.1).

### Utility Classes and Helpers

Beyond the UI, the `utils` namespace provides critical logic for data formatting and system integration. High-performance time formatting is handled by `utils::formatSeconds` [src/utils/util.cc:164-188](), which bypasses heavy `QTime` objects for relative timestamp calculations.

The utility layer is responsible for:
*   **Theme Management**: A global theme engine in `utils::setTheme` [src/utils/util.cc:79-162]() that implements a custom "Dark Theme" with specific palettes for code-heavy interfaces.
*   **Icon Pipeline**: An SVG-to-Pixmap rendering pipeline with caching and color injection [src/utils/util.cc:47-77]().
*   **Temporal Indexing**: Classes like `TimeIndex` (documented in child pages) enable $O(\log N)$ lookups across massive CAN log files.

For details on core utilities and performance-oriented data structures, see [Utility Classes](#9.2).

### Component Relationships

The following diagram illustrates how shared utilities and widgets bridge the gap between raw data/settings and the high-level UI panels.

**Utility and Widget Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Interface"
        "Visual Styling"
        "Data Formatting"
    end

    subgraph "Code Entity Space"
        "User Interface" --> "ChartsToolBar"["ChartsToolBar [src/modules/charts/components/charts_toolbar.h]"]
        "ChartsToolBar" --> "ToolButton"["ToolButton [src/widgets/tool_button.h]"]
        "ChartsToolBar" --> "LogSlider"["LogSlider [src/widgets/common.h]"]
        
        "Visual Styling" --> "setTheme"["utils::setTheme() [src/utils/util.cc]"]
        "setTheme" --> "isDarkTheme"["utils::isDarkTheme() [src/utils/util.cc]"]
        "setTheme" --> "icon_pipe"["utils::icon() [src/utils/util.cc]"]
        
        "Data Formatting" --> "fmt_sec"["utils::formatSeconds() [src/utils/util.cc]"]
        "Data Formatting" --> "dbl_str"["utils::doubleToString() [src/utils/util.cc]"]
    end
```
Sources: [src/utils/util.h:11-27](), [src/widgets/common.h:7-38](), [src/modules/charts/components/charts_toolbar.h:16-57]()

### Shared Infrastructure Overview

The application utilizes a centralized initialization and styling approach to maintain a cohesive look across different operating systems.

| Category | Key Entities | Responsibility |
| :--- | :--- | :--- |
| **Theme** | `utils::setTheme` | Manages `QPalette` and global widget "polishing" [src/utils/util.cc:158-161](). |
| **Icons** | `utils::icon` | Loads SVGs from `:/assets/`, applies colors, and caches results [src/utils/util.cc:47-75](). |
| **Time** | `formatSeconds` | Converts double timestamps to `HH:mm:ss.zzz` or `yyyy-MM-dd` [src/utils/util.cc:164-168](). |
| **Input** | `LogSlider` | Maps linear slider movement to logarithmic value scales [src/widgets/common.cc:36-52](). |
| **Layout** | `createVLine` | Standardized vertical separator for toolbars [src/widgets/common.cc:67-74](). |

**Widget Hierarchy and Utility Usage**
```mermaid
graph LR
    subgraph "Widgets [src/widgets/]"
        "TabBar"["TabBar"]
        "LogSlider"["LogSlider"]
        "ElidedLabel"["ElidedLabel"]
    end

    subgraph "Utilities [src/utils/]"
        "ThemeEng"["setTheme"]
        "IconEng"["icon"]
        "StrUtils"["doubleToString"]
    end

    "LogSlider" -.-> "StrUtils"
    "TabBar" -.-> "IconEng"
    "ChartsToolBar"["ChartsToolBar [src/modules/charts/components/charts_toolbar.cc]"] --> "LogSlider"
    "ChartsToolBar" --> "IconEng"
    "ChartsToolBar" --> "ThemeEng"
```
Sources: [src/widgets/common.cc:1-74](), [src/utils/util.cc:22-190](), [src/modules/charts/components/charts_toolbar.cc:11-34]()

---

# Page: UI Widget Library

# UI Widget Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/components/charts_toolbar.cc](src/modules/charts/components/charts_toolbar.cc)
- [src/modules/charts/components/charts_toolbar.h](src/modules/charts/components/charts_toolbar.h)
- [src/widgets/common.cc](src/widgets/common.cc)
- [src/widgets/common.h](src/widgets/common.h)
- [src/widgets/debounced_line_edit.cc](src/widgets/debounced_line_edit.cc)
- [src/widgets/debounced_line_edit.h](src/widgets/debounced_line_edit.h)
- [src/widgets/guide_overlay.cc](src/widgets/guide_overlay.cc)
- [src/widgets/guide_overlay.h](src/widgets/guide_overlay.h)
- [src/widgets/status_bar.cc](src/widgets/status_bar.cc)
- [src/widgets/status_bar.h](src/widgets/status_bar.h)
- [src/widgets/tool_button.cc](src/widgets/tool_button.cc)
- [src/widgets/tool_button.h](src/widgets/tool_button.h)
- [src/widgets/validators.cc](src/widgets/validators.cc)
- [src/widgets/validators.h](src/widgets/validators.h)

</details>



The Cabana UI Widget Library provides a set of specialized, reusable components designed for the high-performance demands of CAN bus analysis. These widgets extend standard Qt components to handle logarithmic scaling, bit-level data entry validation, debounced searching, and real-time system monitoring.

## Core Interaction Widgets

### ToolButton
The `ToolButton` class is the standard interactive element used in toolbars throughout Cabana. It extends `QToolButton` to provide automatic theme-aware icon management and hover state colorization [src/widgets/tool_button.h:7-13]().

*   **Theme Integration**: It listens for `Settings::changed` signals to refresh icons when the application theme switches [src/widgets/tool_button.cc:19-20]().
*   **Icon Utility**: It uses `utils::icon()` to load and tint icons based on the current system palette [src/widgets/tool_button.cc:30-31]().
*   **Hover Effects**: Supports an optional `hover_color` that tints the icon when the mouse enters the widget area [src/widgets/tool_button.cc:41-46]().

### LogSlider
`LogSlider` provides a logarithmic scale for `QSlider`, essential for navigating wide time ranges in the `ChartsToolBar` where linear scaling would be too coarse for fine adjustments [src/widgets/common.h:18-30]().

*   **Scaling Logic**: It maps the integer slider range to a logarithmic space using a `factor` (typically 1000) and `std::log10` [src/widgets/common.cc:36-41]().
*   **Value Calculation**: The `value()` function converts the current slider position back to a power of 10 to provide the actual time interval in seconds [src/widgets/common.cc:43-46]().

### DebouncedLineEdit
Used for filtering long lists (like the Message List or Signal Tree), this widget delays emitting its text-changed signal until the user has stopped typing for a specified duration (typically 200ms). This prevents expensive UI re-renders on every keystroke.

**Sources:** [src/widgets/tool_button.cc:1-20](), [src/widgets/common.cc:34-53](), [src/modules/charts/components/charts_toolbar.cc:117-126]()

## Specialized Display Components

### ElidedLabel
A `QLabel` subclass that automatically truncates text with an ellipsis (...) if it exceeds the available width, rather than forcing the layout to expand [src/widgets/common.h:32-36](). It uses `QFontMetrics::elidedText` during its `paintEvent` to calculate the displayed string [src/widgets/common.cc:61-65]().

### TabBar
A customized `QTabBar` that adds a "Close" button to every tab by default [src/widgets/common.cc:13-22]().
*   **Implementation**: When `addTab` is called, it creates a `ToolButton` with a close icon and sets it as the `RightSide` button for that tab index [src/widgets/common.cc:15-19]().
*   **Data Flow**: Clicking the button triggers `closeTabClicked`, which identifies the tab index and emits `tabCloseRequested(index)` [src/widgets/common.cc:24-32]().

### GuideOverlay
The `GuideOverlay` provides an interactive help layer that appears when the user presses **F1**. It creates a translucent black overlay across the entire window [src/widgets/guide_overlay.cc:15-17]().

*   **Contextual Help**: It iterates through major UI components (`MessageList`, `BinaryView`, `SignalEditor`, etc.) and extracts their `whatsThis()` strings [src/widgets/guide_overlay.cc:19-24]().
*   **Rendering**: Help text is rendered as HTML using `QTextDocument` and positioned at the center of the target widget [src/widgets/guide_overlay.cc:26-40]().

**Sources:** [src/widgets/common.cc:56-65](), [src/widgets/common.cc:13-32](), [src/widgets/guide_overlay.cc:8-24]()

## Input Validation

Cabana uses custom validators to ensure DBC data integrity. These are primarily used in the Signal Editor and Message Inspector.

| Validator | Purpose | Key Behavior |
| :--- | :--- | :--- |
| `NameValidator` | DBC Name fields | Replaces spaces with underscores and enforces `\w+` regex [src/widgets/validators.cc:5-10](). |
| `DoubleValidator` | Signal factor/offset | Uses C-locale (dot decimal) and blocks scientific notation ('e') to match DBC standards [src/widgets/validators.cc:12-32](). |
| `NodeValidator` | Message Sender/Receiver | Enforces alphanumeric naming conventions for DBC nodes. |

**Sources:** [src/widgets/validators.cc:1-32](), [src/widgets/validators.h:6-19]()

## System Monitoring

### StatusBar
The `StatusBar` serves as the primary diagnostic display for the application, monitoring both local system resources and remote stream health.

*   **System Metrics**: A 2-second timer triggers `updateMetrics()`, which reads `/proc/self/stat` (Linux) or `task_info` (macOS) to calculate CPU and Memory usage [src/widgets/status_bar.cc:105-187]().
*   **Live Stream Monitoring**: When connected to a live device via `DeviceStream`, it connects to the `eventsMerged` signal to calculate real-time data rates (events per second and bytes per second) [src/widgets/status_bar.cc:69-103]().
*   **Download Progress**: Displays a `QProgressBar` for remote route downloads, showing total size and percentage [src/widgets/status_bar.cc:189-200]().

**Sources:** [src/widgets/status_bar.cc:27-67](), [src/widgets/status_bar.cc:105-132]()

## Component Relationships

### Widget Data Flow: Live Monitoring
The following diagram illustrates how the `StatusBar` aggregates data from the system and the stream abstraction to update the UI.

```mermaid
graph TD
    subgraph "Data Sources"
        PROC["/proc/stat & /proc/self/statm"]
        STREAM["AbstractStream::eventsMerged"]
    end

    subgraph "StatusBar (Entity: StatusBar)"
        TIMER["QTimer (2000ms)"]
        MONITOR["monitorLiveStream()"]
        METRICS["updateMetrics()"]
        
        LAB_CPU["cpu_label_"]
        LAB_MEM["mem_label_"]
        LAB_LIVE["live_stats_label_"]
    end

    PROC -->|Read| METRICS
    TIMER -->|Trigger| METRICS
    STREAM -->|Signal| MONITOR
    
    METRICS -->|Set Text| LAB_CPU
    METRICS -->|Set Text| LAB_MEM
    MONITOR -->|Calculate Stats| LAB_LIVE
```
**Sources:** [src/widgets/status_bar.cc:64-67](), [src/widgets/status_bar.cc:69-81](), [src/widgets/status_bar.cc:105-132]()

### Widget Data Flow: User Interaction
This diagram shows how shared widgets like `LogSlider` and `ToolButton` interact with global application state in the `ChartsToolBar`.

```mermaid
graph LR
    subgraph "Shared Widgets"
        LS["LogSlider (range_slider)"]
        TB["ToolButton (undo_btn)"]
    end

    subgraph "Application State"
        SET["Settings (global)"]
        SM["StreamManager (stream)"]
        UNDO["QUndoStack (zoom_undo_stack)"]
    end

    LS -->|valueChanged| SET
    SET -->|chart_range| LS
    
    TB -->|clicked| UNDO
    UNDO -->|undo/redo| SM
    SM -->|timeRangeChanged| TB
```
**Sources:** [src/modules/charts/components/charts_toolbar.cc:27-34](), [src/modules/charts/components/charts_toolbar.cc:138-144](), [src/modules/charts/components/charts_toolbar.cc:171-174]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/segment_tree.cc](src/utils/segment_tree.cc)
- [src/utils/segment_tree.h](src/utils/segment_tree.h)
- [src/utils/series_bounds.cc](src/utils/series_bounds.cc)
- [src/utils/series_bounds.h](src/utils/series_bounds.h)
- [src/utils/system_signal_handler.cc](src/utils/system_signal_handler.cc)
- [src/utils/system_signal_handler.h](src/utils/system_signal_handler.h)
- [src/utils/time_index.h](src/utils/time_index.h)
- [src/utils/util.cc](src/utils/util.cc)
- [src/utils/util.h](src/utils/util.h)

</details>



The utility layer provides foundational data structures and helper functions optimized for high-performance CAN data processing and visualization. This includes $O(\log N)$ temporal lookups, hierarchical range-query structures for chart scaling, and cross-platform UI helpers.

## Temporal Indexing: TimeIndex

The `TimeIndex` template class is used to accelerate searches within large temporal datasets (such as CAN message logs). It creates a bucketed index where each bucket represents a 1-second interval, allowing the system to quickly narrow down search ranges for specific timestamps.

### Implementation Details
*   **Syncing**: The `sync` function [src/utils/time_index.h:9-32]() populates the `indices_` vector. It maps every second of the log to the first data index occurring within that second.
*   **Bound Lookups**: `getBounds` [src/utils/time_index.h:35-48]() returns a `std::pair<size_t, size_t>` representing the minimum and maximum possible indices for a given `search_ts`. This reduces search complexity from $O(N)$ to $O(\log N)$ when combined with binary search.

### TimeIndex Data Flow
Title: TimeIndex Mapping Logic
```mermaid
graph LR
    subgraph "Data Space (vector<T>)"
        D0["Index 0 (0.1s)"]
        D1["Index 1 (0.9s)"]
        D2["Index 2 (1.2s)"]
        D3["Index 3 (2.5s)"]
    end

    subgraph "TimeIndex (indices_)"
        S0["Bucket 0 (0s)"] --> D0
        S1["Bucket 1 (1s)"] --> D2
        S2["Bucket 2 (2s)"] --> D3
    end

    Query["getBounds(search_ts: 1.5s)"] --> S1
    S1 --> Result["Range: [Index 2, Index 3]"]
```
**Sources:** [src/utils/time_index.h:1-57]()

## Range Query Optimization

Cabana uses two specialized structures to provide instant Y-axis scaling and data decimation for charts, even when handling millions of data points.

### SeriesBounds (Mipmapping)
`SeriesBounds` implements a hierarchical mipmap structure with a `BRANCH_FACTOR` of 8 [src/utils/series_bounds.h:29](). It is optimized for streaming data, allowing points to be added one-by-one while propagating min/max values up the tree.

*   **`addPoint(double y)`**: Propagates the new value through `levels_`. If a bucket is filled, it updates the parent level [src/utils/series_bounds.cc:3-33]().
*   **`query(int l, int r, ...)`**: Recursively finds the highest-level buckets that fit entirely within the requested index range $[l, r]$, providing $O(\log_8 N)$ performance [src/utils/series_bounds.cc:35-64]().

### SegmentTree
The `SegmentTree` class provides a standard segment tree implementation for static datasets.
*   **`build`**: Constructs a tree where each node stores the `{min, max}` of its children [src/utils/segment_tree.cc:5-11]().
*   **`get_minmax`**: Performs range min/max queries in $O(\log N)$ time [src/utils/segment_tree.cc:26-34]().

**Sources:** [src/utils/series_bounds.h:1-41](), [src/utils/series_bounds.cc:1-70](), [src/utils/segment_tree.h:1-17](), [src/utils/segment_tree.cc:1-35]()

## System Signal Handling

The `SystemSignalHandler` ensures that Cabana exits gracefully when receiving OS signals like `SIGINT` (Ctrl+C) or `SIGTERM`.

Because Qt's event loop cannot directly handle POSIX signals safely, this class uses the **Unix Signal Pipe** pattern:
1.  A `socketpair` is created during initialization [src/utils/system_signal_handler.cc:9-11]().
2.  The static `signalHandler` writes the signal number into one end of the pipe [src/utils/system_signal_handler.cc:24]().
3.  A `QSocketNotifier` monitors the other end of the pipe within the Qt event loop [src/utils/system_signal_handler.cc:13-14]().
4.  When data is available, `handleSigTerm` is triggered to close all windows and exit the application [src/utils/system_signal_handler.cc:26-34]().

**Sources:** [src/utils/system_signal_handler.h:1-19](), [src/utils/system_signal_handler.cc:1-35]()

## General Helpers (util.cc)

The `utils` namespace contains a variety of helper functions for string formatting, theme management, and icon rendering.

### Formatting and Conversion
| Function | Description |
| :--- | :--- |
| `doubleToString` | Converts doubles to strings with specific precision, stripping trailing zeros [src/utils/util.cc:28-38](). |
| `formatSeconds` | Formats relative or absolute timestamps into `HH:mm:ss.zzz` or `yyyy-MM-dd` formats [src/utils/util.cc:164-188](). |
| `toHex` | Converts a byte array to an uppercase hex string with optional separators [src/utils/util.h:23-25](). |
| `num_decimals` | Determines the number of decimal places in a double for UI precision [src/utils/util.cc:40-45](). |

### Theme and UI
*   **`setTheme`**: Manages the application palette. It supports a custom `DARK_THEME` inspired by modern IDEs, using blue-grey undertones (e.g., `#191a22` for `bg_base`) [src/utils/util.cc:79-162]().
*   **`icon`**: Loads SVG icons from resources, applies a color (based on theme), and caches the resulting `QPixmap` [src/utils/util.cc:47-77]().

### Code Entity Mapping
Title: Utility Namespace Mapping
```mermaid
classDiagram
    class utils {
        <<namespace>>
        +doubleToString(double value, int precision)
        +formatSeconds(double sec, bool absolute)
        +setTheme(int theme)
        +icon(QString id, QSize size)
        +toHex(uint8_t* dat, int size)
    }

    class SeriesBounds {
        -vector<vector<BoundsNode>> levels_
        +addPoint(double y)
        +query(int l, int r)
    }

    class SystemSignalHandler {
        -int sig_fd[2]
        -QSocketNotifier* sn
        +signalHandler(int s)$
        +handleSigTerm()
    }

    class TimeIndex {
        -vector<size_t> indices_
        +sync(data, start, end)
        +getBounds(start, search, total)
    }

    SystemSignalHandler --|> QObject
```
**Sources:** [src/utils/util.h:1-30](), [src/utils/util.cc:1-190]()

---

# Page: OpenDBC Bundled Database

# OpenDBC Bundled Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_file.cc](src/core/dbc/dbc_file.cc)
- [src/core/dbc/dbc_file.h](src/core/dbc/dbc_file.h)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)

</details>



Cabana includes a comprehensive collection of vehicle network definitions from the [commaai/opendbc](https://github.com/commaai/opendbc) project. These files are located in the `data/opendbc/` directory and enable Cabana to automatically decode CAN traffic for over 90 vehicle models without manual configuration.

## Database Structure

The bundled database consists of two primary components:
1.  **DBC Files**: Standardized CAN database files (`.dbc`) containing message IDs, signal layouts (bit start, size, endianness), and scaling factors [src/core/dbc/dbc_file.cc:11-18]().
2.  **Fingerprint Mapping**: A JSON manifest (`car_fingerprint_to_dbc.json`) that maps internal openpilot car identifiers to their corresponding DBC file names [src/modules/dbc/dbc_controller.cc:25-29]().

### Data Flow: Automatic DBC Selection

When a stream is opened, Cabana attempts to identify the vehicle and load the correct definition automatically. The `DbcController` manages this lookup process.

Title: DBC Auto-Loading Sequence
```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant DC as DbcController
    participant DM as dbc::Manager
    participant DF as dbc::File

    SM->>DC: loadFromFingerprint(fingerprint)
    Note over DC: Look up in car_fingerprint_to_dbc.json
    DC->>DC: GetOpendbcFilePath(dbc_name)
    DC->>DM: open(SourceSet, filename)
    DM->>DF: new File(filename)
    DF->>DF: parse(content)
    Note right of DF: RE_MESSAGE & RE_SIGNAL regex
    DF-->>DM: msgs map populated
    DM-->>DC: Success
    DC-->>SM: DBC Loaded
```
Sources: [src/modules/dbc/dbc_controller.cc:78-85](), [src/core/dbc/dbc_file.cc:20-29](), [src/core/dbc/dbc_file.cc:76-116]()

## DbcController Implementation

The `DbcController` class acts as the bridge between the filesystem, the bundled OpenDBC assets, and the UI. It is initialized in `MainWindow` [src/mainwin.cc:30]().

### Key Methods

| Method | Role | Source |
| :--- | :--- | :--- |
| `loadFromFingerprint` | Maps an openpilot fingerprint string to a bundled DBC file. | [src/modules/dbc/dbc_controller.cc:78-85]() |
| `populateOpendbcFiles` | Scans `data/opendbc/` for `.dbc` files to populate the "Load DBC from commaai/opendbc" menu. | [src/modules/dbc/dbc_controller.cc:165-176]() |
| `GetOpendbcFilePath` | Helper to resolve absolute paths for bundled assets. | [src/modules/dbc/dbc_controller.cc:20-22]() |
| `saveFile` | Writes modifications back to the filesystem, updating the `UndoStack` state. | [src/modules/dbc/dbc_controller.cc:116-125]() |

Sources: [src/modules/dbc/dbc_controller.cc:1-176](), [src/modules/dbc/dbc_controller.h:14-48]()

## Parser Engine (`dbc::File`)

The `dbc::File` class handles the heavy lifting of translating the text-based DBC format into the internal `msgs` map [src/core/dbc/dbc_file.h:43](). It uses high-performance regular expressions to extract data:

*   **Messages (`BO_`)**: Parsed via `RE_MESSAGE` to extract address, name, size, and transmitter [src/core/dbc/dbc_file.cc:13, 118-132]().
*   **Signals (`SG_`)**: Parsed via `RE_SIGNAL` to extract bit positioning, endianness, and physical scaling factors [src/core/dbc/dbc_file.cc:12, 134-180]().
*   **Value Tables (`VAL_`)**: Maps numeric signal values to human-readable strings (e.g., `0` -> `OFF`) [src/core/dbc/dbc_file.cc:202-219]().
*   **Comments (`CM_`)**: Supports multi-line descriptions for both messages and signals [src/core/dbc/dbc_file.cc:182-200]().

Title: Internal Representation of DBC Data
```mermaid
classDiagram
    class "dbc::File" {
        +QString filename
        +map~uint32_t,Msg~ msgs
        +parse(QString content)
        +saveToFile(QString fn)
    }
    class "dbc::Msg" {
        +uint32_t address
        +QString name
        +vector~Signal*~ sigs
        +update()
    }
    class "dbc::Signal" {
        +QString name
        +int start_bit
        +int size
        +double factor
        +double offset
        +vector~Value~ value_table
    }
    "dbc::File" *-- "dbc::Msg" : contains
    "dbc::Msg" *-- "dbc::Signal" : contains
```
Sources: [src/core/dbc/dbc_file.h:10-45](), [src/core/dbc/dbc_file.cc:115-116]()

## Managing Bundled Files via UI

Users can interact with the bundled database through the `File` menu in `MainWindow` [src/mainwin.cc:80-118]().

1.  **Load DBC from commaai/opendbc**: This menu is dynamically populated by `DbcController::populateOpendbcFiles` [src/modules/dbc/dbc_controller.cc:165](). It lists every file found in the local `data/opendbc` directory.
2.  **Manage DBC Files**: Allows assigning specific DBC files to individual CAN buses (e.g., Bus 0 for Powertrain, Bus 2 for Radar) [src/modules/dbc/dbc_controller.cc:178-200]().
3.  **Recent Files**: `DbcController` persists a list of recently used files in the application settings, allowing quick access to frequently edited vehicle definitions [src/modules/dbc/dbc_controller.cc:151-163]().

### Updating the Database

To add a new vehicle or update an existing definition:
1.  Place the new `.dbc` file in `data/opendbc/`.
2.  If automatic loading is desired, add the car's fingerprint and the filename (without extension) to `data/opendbc/car_fingerprint_to_dbc.json` [src/modules/dbc/dbc_controller.cc:79-83]().
3.  Restart Cabana or use the "Load DBC from commaai/opendbc" menu to refresh the list [src/mainwin.cc:101-102]().

Sources: [src/mainwin.cc:80-118](), [src/modules/dbc/dbc_controller.cc:25-29](), [src/modules/dbc/dbc_controller.cc:165-176]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_signal.cc](src/core/dbc/dbc_signal.cc)
- [src/core/dbc/dbc_signal.h](src/core/dbc/dbc_signal.h)
- [src/core/streams/abstract_stream.cc](src/core/streams/abstract_stream.cc)
- [src/core/streams/abstract_stream.h](src/core/streams/abstract_stream.h)
- [src/core/streams/message_state.cc](src/core/streams/message_state.cc)
- [src/core/streams/message_state.h](src/core/streams/message_state.h)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/charts/chart.cc](src/modules/charts/chart.cc)
- [src/modules/charts/chart.h](src/modules/charts/chart.h)
- [src/modules/charts/components/chart_signal.cc](src/modules/charts/components/chart_signal.cc)
- [src/modules/charts/components/chart_signal.h](src/modules/charts/components/chart_signal.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)
- [src/modules/inspector/binary/binary_delegate.cc](src/modules/inspector/binary/binary_delegate.cc)
- [src/modules/inspector/binary/binary_delegate.h](src/modules/inspector/binary/binary_delegate.h)
- [src/modules/inspector/binary/binary_model.cc](src/modules/inspector/binary/binary_model.cc)
- [src/modules/inspector/binary/binary_model.h](src/modules/inspector/binary/binary_model.h)
- [src/modules/inspector/binary/binary_view.h](src/modules/inspector/binary/binary_view.h)
- [src/modules/inspector/history/history_model.cc](src/modules/inspector/history/history_model.cc)
- [src/modules/inspector/history/history_model.h](src/modules/inspector/history/history_model.h)
- [src/modules/inspector/history/message_history.cc](src/modules/inspector/history/message_history.cc)
- [src/modules/message_list/message_list.cc](src/modules/message_list/message_list.cc)
- [src/modules/message_list/message_model.cc](src/modules/message_list/message_model.cc)
- [src/modules/message_list/message_model.h](src/modules/message_list/message_model.h)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within Cabana. It serves as a technical reference for onboarding engineers to understand how high-level CAN bus reverse-engineering concepts map to specific C++ classes and data structures.

## Core Data Concepts

### MessageId
A unique identifier for a CAN message, consisting of a `source` (bus ID) and an `address` (CAN ID).
*   **Implementation:** Defined as a struct used as a key in most maps throughout the system.
*   **Sources:** [src/core/streams/abstract_stream.h:15-25]()

### CanEvent
The fundamental unit of data in Cabana. It represents a single raw CAN frame captured at a specific point in time.
*   **Implementation:** A packed struct containing `mono_ns` (monotonic timestamp), `src`, `address`, and a flexible array member `dat` for the payload.
*   **Memory Management:** Allocated using `MonotonicBuffer` to ensure cache locality and fast sequential access.
*   **Sources:** [src/core/streams/abstract_stream.h:30-40](), [src/core/streams/abstract_stream.cc:189-197]()

### MessageState
The "live" internal state of a specific `MessageId`. It performs real-time analysis on incoming data, such as frequency calculation and bit-flip tracking.
*   **Implementation:** `class MessageState`. It maintains a `ByteAnalysis` array to track patterns like `Increasing` or `Toggle`.
*   **Data Flow:** `AbstractStream::processNewMessage` updates the `MessageState` for every incoming packet.
*   **Sources:** [src/core/streams/message_state.h:18-61](), [src/core/streams/message_state.cc:38-77]()

### MessageSnapshot
A thread-safe, read-only copy of a `MessageState` used by the UI thread for rendering.
*   **Implementation:** `class MessageSnapshot`. It is updated from `MessageState` during the `commitSnapshots` cycle.
*   **Sources:** [src/core/streams/message_state.h:63-82](), [src/core/streams/abstract_stream.cc:32-68]()

## Data Analysis Terms

### Bit-Flip Tracking
The process of counting how many times a specific bit has changed its value (0 to 1 or 1 to 0). This is used to generate heatmaps in the Binary View.
*   **Implementation:** Tracked in `MessageState::bit_flips` and visualized via `BinaryModel::updateState`.
*   **Sources:** [src/core/streams/message_state.cc:59-63](), [src/modules/inspector/binary/binary_model.cc:173-183]()

### DataPattern
An enumeration classifying the behavior of a byte over time based on its value history.
*   **Values:** `None`, `Increasing`, `Decreasing`, `Toggle`, `RandomlyNoisy`.
*   **Implementation:** Calculated in `MessageState::updateByteAnalysis` using an Exponential Moving Average (EMA) of change rates and trend streaks.
*   **Sources:** [src/core/streams/message_state.h:11-16](), [src/core/streams/message_state.cc:104-132]()

### Masking (DBC & Suppressed)
The logic used to ignore certain bits during analysis.
*   **DBC Mask:** Bits already defined in the DBC file.
*   **Suppressed Mask:** Bits manually "muted" by the user to filter out noise.
*   **Combined Mask:** The bitwise OR of both, stored in `MessageState::mask_`.
*   **Sources:** [src/core/streams/message_state.cc:99-102](), [src/core/streams/message_state.cc:143-160]()

## System Architecture

### Stream Abstraction
The interface for all data sources (Live ZMQ, SocketCAN, or Replay logs).
*   **Entity:** `AbstractStream`.
*   **Key Functions:** `processNewMessage` (ingest), `commitSnapshots` (sync to UI), and `seekTo` (temporal navigation).
*   **Sources:** [src/core/streams/abstract_stream.h:70-120](), [src/core/streams/abstract_stream.cc:19-30]()

### The Commit Cycle
The mechanism that synchronizes the background processing thread with the UI thread.

**Data Flow: Ingest to Render**
```mermaid
graph TD
    subgraph "Producer Thread (AbstractStream)"
        A["Raw CAN Data"] -->|processNewMessage| B["MessageState (Master)"]
        B --> C["Update Analysis/Freq"]
    end

    subgraph "UI Thread (Main)"
        D["QTimer (FPS)"] -->|commitSnapshots| E["Lock Mutex"]
        E --> F["Copy MessageState to MessageSnapshot"]
        F --> G["Unlock Mutex"]
        G --> H["Emit snapshotsUpdated()"]
        H --> I["MessageModel::onSnapshotsUpdated"]
        I --> J["View Refresh (Hex/Signals)"]
    end
    
    C -.->|dirty_ids| E
```
*   **Sources:** [src/core/streams/abstract_stream.cc:32-68](), [src/modules/message_list/message_model.cc:145-166]()

## UI Components & Entities

### MessageModel
The tabular data provider for the main message list.
*   **Implementation:** `class MessageModel` (inherits `QAbstractTableModel`).
*   **Responsibilities:** Filtering by bus/ID/name, sorting, and providing `MessageSnapshot` pointers to the `MessageDelegate`.
*   **Sources:** [src/modules/message_list/message_model.h:11-85](), [src/modules/message_list/message_model.cc:32-61]()

### BinaryModel
The logic behind the 8xN bit grid in the Message Inspector.
*   **Implementation:** `class BinaryModel`.
*   **Responsibilities:** Mapping `dbc::Signal` bit ranges to grid cells, calculating heatmap intensity, and determining signal borders.
*   **Sources:** [src/modules/inspector/binary/binary_model.h:20-87](), [src/modules/inspector/binary/binary_model.cc:66-88]()

### ChartSignal
A bridge between a DBC Signal and a QtCharts series.
*   **Implementation:** `struct ChartSignal`.
*   **Responsibilities:** Managing the `QXYSeries` and its associated data buffer for rendering.
*   **Sources:** [src/modules/charts/chart.h:15-25](), [src/modules/charts/chart.cc:102-114]()

## Mapping: Natural Language to Code Entities

The following diagram maps common engineering tasks to the primary classes responsible for them.

**Entity Map: Feature to Class**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        N1["'I want to change how the HEX looks'"]
        N2["'I want to add a new data source'"]
        N3["'I want to save my DBC edits'"]
        N4["'I want to filter the message list'"]
        N5["'I want to see message history'"]
    end

    subgraph "Code Entity (Class/File)"
        C1["MessageDelegate"]
        C2["AbstractStream"]
        C3["DbcController"]
        C4["MessageModel"]
        C5["MessageHistoryModel"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
    N5 --- C5

    style C1 font-family:monospace
    style C2 font-family:monospace
    style C3 font-family:monospace
    style C4 font-family:monospace
    style C5 font-family:monospace
```
*   **Sources:** [src/modules/message_list/message_delegate.h](), [src/core/streams/abstract_stream.h](), [src/modules/dbc/dbc_controller.h](), [src/modules/message_list/message_model.h](), [src/modules/inspector/history/history_model.h]()

## Technical Terms Summary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DBC** | Database CAN; a file format defining how raw bytes map to physical signals. | [src/core/dbc/dbc_file.h]() |
| **Bus/Source** | The physical or virtual CAN network index (e.g., Bus 0, Bus 1). | [src/core/streams/abstract_stream.h:15]() |
| **Monotonic Time** | Nanoseconds since boot, used for all temporal logic in Cabana. | [src/core/streams/abstract_stream.cc:15-17]() |
| **LSB/MSB** | Least Significant Bit / Most Significant Bit; critical for signal bit-ordering. | [src/modules/inspector/binary/binary_model.cc:80-81]() |
| **EMA** | Exponential Moving Average; used for frequency and noise smoothing. | [src/core/streams/message_state.cc:10-15]() |
| **UndoStack** | Global `QUndoStack` managing all DBC modifications. | [src/mainwin.cc:120-136]() |

*   **Sources:** [src/core/streams/message_state.cc:10-15](), [src/modules/inspector/binary/binary_model.cc:80-81](), [src/mainwin.cc:120-136]()