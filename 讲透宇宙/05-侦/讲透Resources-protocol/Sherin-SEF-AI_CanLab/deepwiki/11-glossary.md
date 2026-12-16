<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [canlab/core/data/CANBOAT-NOTICE.txt](canlab/core/data/CANBOAT-NOTICE.txt)
- [canlab/core/data/n2k_pgns.json](canlab/core/data/n2k_pgns.json)
- [canlab/core/j1939.py](canlab/core/j1939.py)
- [canlab/core/log_parser.py](canlab/core/log_parser.py)
- [canlab/core/multiframe.py](canlab/core/multiframe.py)
- [canlab/core/n2k_db.py](canlab/core/n2k_db.py)
- [canlab/core/openpilot_parser.py](canlab/core/openpilot_parser.py)
- [canlab/core/safety.py](canlab/core/safety.py)
- [canlab/core/state.py](canlab/core/state.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [docs/reference.html](docs/reference.html)
- [docs/site_src/pages.py](docs/site_src/pages.py)
- [tests/real_data/README.md](tests/real_data/README.md)
- [tests/test_n2k_db.py](tests/test_n2k_db.py)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)
- [tools/build_n2k_table.py](tools/build_n2k_table.py)

</details>



This leaf documentation page provides rigorous technical definitions and code pointers for CanLab- and CAN-domain terms used across the codebase, UI widgets, analysis engines, and diagnostic protocols. 

---

## 1. Core Architecture & State Management

### AppState
`AppState` is a process-wide QObject singleton managing application-wide state, data models, active bus connections, filters, and event dispatching (`canlab/core/state.py:6-35`). It defines signals for cross-component coordination such as `frames_updated`, `can_connected`, `dbc_updated`, and `tx_armed_changed` (`canlab/core/state.py:7-29`).

- **Implementation:** Subclasses `QObject` to integrate with Qt's event loop and signal-slot mechanism. Holds references to `FrameStore` (`canlab/core/state.py:43`), active `BusHub` (`canlab/core/state.py:47`), and cached metadata like periodicities and AI memory (`canlab/core/state.py:57-58`).

Sources: `canlab/core/state.py:1-43`

### Workspace
Workspaces represent top-level groupings of the 16 analytical tabs (Capture, Explore, Detect, Define, Bus), organized via `WorkspaceBar` (`canlab/ui/workspace_bar.py`) and hosted inside `MainWindow` (`canlab/mainwindow.py:72`).

- **Implementation:** Tabs are categorized into functional domains, allowing rapid context switching between raw frame inspection (`FramesTab`), statistical mining (`AutoRETab`), protocol diagnostics (`DiagnosticsTab`), and DBC editing (`DBCBuilderTab`).

Sources: `canlab/mainwindow.py:18-33`, `canlab/ui/workspace_bar.py:1-50`

---

## 2. Bus I/O, Safety & Hardware Interfacing

### ARM TX
The global transmit gate boolean interlock that defaults to disarmed (`false`), enforcing that no outbound frames—whether from injection, replay, fuzzing, gateway forwarding, or diagnostic requests (UDS, OBD-II, XCP, DoIP)—can reach any hardware interface or virtual bus (`README.md:42-55`, `canlab/core/safety.py`).

- **Implementation:** Centralized in `canlab/core/safety.py`, every transmit function calls the global check before dispatching to hardware. Disarming synchronously halts and joins active background injection/fuzzing threads.

Sources: `README.md:42-55`, `canlab/core/safety.py:1-60`

### Panda Safety Mode & Listen-Only
Hardware-level and driver-level restrictions applied to Red/Black/White Panda devices and SocketCAN interfaces. `SAFETY_NOOUTPUT` is the default safe mode where the hardware driver blocks all transmissions (`canlab/mainwindow.py:107-108`). Listen-only mode (`CAN_MODE_LISTEN_ONLY`) configures controllers to sample bus traffic without acknowledging frames (ACK) or generating error flags.

- **Sources:** `canlab/mainwindow.py:107-108`, `canlab/core/safety.py:1-45`

### BusHub
`BusHub` abstracts live bus acquisition, managing a dedicated background receive thread that reads raw frames from `python-can` interfaces or GVRET serial ports, batches incoming data, and dispatches it through a capped NumPy ring buffer (`canlab/core/bus_hub.py`).

- **Data Flow:**
```mermaid
graph TD
    A["RawBusDriver"] -->|poll| B["BusHubReceiveThread"]
    B -->|batch| C["RingBuffer"]
    C -->|drain timer| D["AppState.append_rows"]
    D -->|signal| E["GUIWidgets"]

    subgraph "BusHub Core Space"
    B
    C
    end
```
Sources: `canlab/core/state.py:46-48`, `canlab/core/bus_hub.py:1-80`

### FrameStore
`FrameStore` is the high-performance underlying data structure storing captured CAN frames in a capped NumPy ring buffer backing canonical DataFrames (`canlab/core/frame_store.py`).

- **Implementation:** Optimized for append-heavy live streams and zero-copy slicing during table refreshes and plot generation, avoiding Python object allocation overhead per frame.

Sources: `canlab/core/state.py:43`, `canlab/core/frame_store.py:1-50`

### GVRET
The open-source serial protocol used by SavvyCAN hardware and Arduino-based CAN shields (like EVTV Due/BeagleBone boards) to stream raw CAN frames, device control commands, and setup parameters over USB serial links (`canlab/core/log_parser.py`).

Sources: `canlab/core/log_parser.py:1-152`

---

## 3. Data Formats & Schemas

### Canonical Schema
The uniform tabular representation produced by all log parsers and consumed by analysis engines, ensuring backend format independence (`canlab/core/log_parser.py:3-15`).

- **Columns:** `Timestamp` (float seconds), `ID` (canonical uppercase hex string), `Bus` (int index), `DLC` (payload byte count), `Extended` (bool for 29-bit), `B0` through `B7` (floats, `NaN` for absent payload bytes), extended CAN FD bytes `B8..B63`, and per-ID `Delta` time elapsed since the previous frame with the same arbitration ID (`canlab/core/log_parser.py:3-7`).

Sources: `canlab/core/log_parser.py:3-100`

### DBC (Database CAN)
Industry-standard text format (`.dbc`) used to define CAN messages, arbitration IDs, signal bit boundaries, scale factors, offsets, units, multiplexers, and value tables (`canlab/core/dbc_manager.py`). Parsed and manipulated internally using `cantools`.

Sources: `canlab/core/dbc_manager.py:1-50`, `canlab/mainwindow.py:15`

### MDF4 (.mf4 / .mdf)
ASAM MDF (Measurement Data Format) version 4 binary container format used by professional data loggers (e.g., CSS Electronics CANedge) to store high-bandwidth automotive bus recordings (`docs/reference.html:31`, `tests/real_data/README.md:97-102`). Read via `asammdf`.

Sources: `docs/reference.html:30-35`, `tests/real_data/README.md:95-112`

### BLF / ASC
Vector binary log format (`.blf`) and ASCII log format (`.asc`), standard exchange formats for Vector CANoe/CANalyzer tools. Handled via `python-can` internal readers and parsers (`canlab/core/log_parser.py:12-14`, `docs/reference.html:31`).

Sources: `canlab/core/log_parser.py:12-14`, `docs/reference.html:30-35`

### rlog / cereal
openpilot binary log format (`rlog`, `qlog`) containing Cap'n Proto events serialized using comma.ai's `cereal` schema definitions vendored under `canlab/core/data/cereal` (`canlab/core/openpilot_parser.py:1-22`). Parsed via `pycapnp`.

Sources: `canlab/core/openpilot_parser.py:1-45`, `docs/reference.html:30-35`

### opendbc
comma.ai's open-source repository of vehicle DBC files. CanLab caches an index of `opendbc` locally in `~/.canlab/opendbc_cache/` to perform automated signal matching against unlabelled captures (`docs/reference.html:37`, `canlab/core/state.py:59`).

Sources: `canlab/core/state.py:59`, `docs/reference.html:36-38`

---

## 4. Heavy Protocols & Diagnostics

### PGN / SPN / FMI / DM1
Society of Automotive Engineers (SAE) J1939 protocol terms parsed in `canlab/core/j1939.py`:
- **PGN (Parameter Group Number):** 18-bit identifier defining a parameter group.
- **SPN (Suspect Parameter Number):** Unique identifier for a specific physical parameter (e.g., Engine Speed).
- **FMI (Failure Mode Identifier):** Describes the nature of a failure (e.g., Data Erratic).
- **DM1 (Diagnostic Message 1):** Active Diagnostic Trouble Codes (DTCs) broadcast periodically by ECUs (`canlab/core/j1939.py:1-40`).

Sources: `canlab/core/j1939.py:1-97`, `canlab/core/j1939_db.py:1-50`

### BAM / RTS/CTS / Fast Packet
Multi-frame transport protocol mechanisms implemented in `canlab/core/multiframe.py`:
- **BAM (Broadcast Announce Message):** J1939 connection management broadcast method unprompted by receivers.
- **RTS/CTS (Request To Send / Clear To Send):** Point-to-point flow-controlled J1939 transport session.
- **Fast Packet:** NMEA 2000 multi-frame mechanism packing segmented payloads into standard 8-byte frames using sequence counters (`canlab/core/multiframe.py:1-25`).

Sources: `canlab/core/multiframe.py:1-75`

### ISO-TP & UDS
- **ISO-TP (ISO 15765-2):** Transport protocol allowing transmission of diagnostic payloads up to 4095 bytes over segmented CAN frames with flow control (`canlab/core/isotp.py`).
- **UDS (Unified Diagnostic Services, ISO 14229):** Application-layer diagnostic protocol running over ISO-TP, supporting services such as Read Data By Identifier (`0x22`), Diagnostic Session Control (`0x10`), and Security Access (`0x27`) (`canlab/core/uds.py`).

Sources: `canlab/core/isotp.py:1-50`, `canlab/core/uds.py:1-50`

### OBD-II PID
On-Board Diagnostics Parameter IDs (ISO 15031-5 / SAE J1979) standardized requests sent to ECU functional address `0x7DF` with responses on `0x7E8`, polled continuously in the OBD Dashboard tab (`canlab/core/obd.py`).

Sources: `canlab/core/obd.py:1-40`, `canlab/core/state.py:96-98`

### XCP & DoIP
- **XCP (Universal Measurement and Calibration Protocol):** ASAM protocol for ECU calibration and memory acquisition over CAN/CAN FD (`canlab/core/xcp.py`).
- **DoIP (Diagnostics over Internet Protocol, ISO 13400):** Encapsulation of UDS diagnostic messages over Ethernet and TCP/IP networks (`canlab/core/doip.py`).

Sources: `canlab/core/xcp.py:1-30`, `canlab/core/doip.py:1-30`, `tests/test_smoke_mainwindow.py:73-76`

---

## 5. Analysis, Filtering & Integrations

### Notch
A filtering mechanism in the Sniffer Tab (`canlab/tabs/sniffer_tab.py`) that suppresses or highlights specific arbitration IDs or byte variations, allowing reverse engineers to isolate specific message streams from noisy background bus traffic.

Sources: `canlab/tabs/sniffer_tab.py:1-60`

### MCP (Model Context Protocol)
The Model Context Protocol server service embedded within CanLab (`canlab/mcp/`), exposing 29 specialized tools over stdio or HTTP transport streams to permit external LLM assistants (such as Claude Desktop) to inspect frames, run detector heuristics, query DBC databases, and execute simulations safely.

Sources: `docs/reference.html:84`, `canlab/mainwindow.py:81`

---
Sources: `README.md:1-158`, `canlab/mainwindow.py:1-1687`, `canlab/core/state.py:1-263`, `canlab/core/log_parser.py:1-444`, `canlab/core/j1939.py:1-519`, `canlab/core/multiframe.py:1-496`, `docs/reference.html:1-151`, `tests/real_data/README.md:1-219`