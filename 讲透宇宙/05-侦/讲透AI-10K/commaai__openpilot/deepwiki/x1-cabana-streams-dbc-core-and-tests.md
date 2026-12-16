<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · extra page Cabana Streams, DBC Core and Tests · fetched 2026-11-19 -->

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

