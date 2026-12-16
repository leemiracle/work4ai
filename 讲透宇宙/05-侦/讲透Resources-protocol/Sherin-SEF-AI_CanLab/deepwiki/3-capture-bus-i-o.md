<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 3 Capture & Bus I/O · fetched 2026-11-16 -->

# Capture & Bus I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/bus_health.py](canlab/core/bus_health.py)
- [canlab/core/bus_hub.py](canlab/core/bus_hub.py)
- [canlab/core/canfd.py](canlab/core/canfd.py)
- [canlab/core/frame_store.py](canlab/core/frame_store.py)
- [canlab/sample_data/generate_sample.py](canlab/sample_data/generate_sample.py)
- [canlab/sample_data/sample_kona_drive.csv](canlab/sample_data/sample_kona_drive.csv)
- [canlab/ui/throttle.py](canlab/ui/throttle.py)
- [tests/fixtures/savvycan_real.csv](tests/fixtures/savvycan_real.csv)
- [tests/test_bus_hub.py](tests/test_bus_hub.py)
- [tests/test_frame_store.py](tests/test_frame_store.py)
- [tests/test_log_parsers.py](tests/test_log_parsers.py)

</details>



The **Capture & Bus I/O** subsystem governs live hardware frame acquisition, thread synchronization, health metering, storage buffering, offline log importing, and headless background recording. CanLab avoids race conditions and dropped frames by enforcing a single receive thread per bus via `BusHub`, routing all consumer requests through lightweight `Subscription` queues [canlab/core/bus_hub.py:3-16](), and storing records in an append-efficient, capped NumPy structure (`FrameStore`) [canlab/core/frame_store.py:1-16]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#333,stroke-width:2px;

    subcode["Hardware / Drivers"] -->|raw bytes| hub["BusHub"]
    subcode2["Log Files / Importers"] -->|parse_log_file| store["FrameStore"]

    hub -->|rx thread recv| sub1["Subscription (GUI Live Table)"]
    hub -->|rx thread recv| sub2["Subscription (ISO-TP / UDS)"]
    hub -->|drain()| store
    
    hub -->|BusLoadMeter| load["BusLoadMeter"]
    hub -->|BusHealthMeter| health["BusHealthMeter"]

    sub1 -->|append_batch| store
    store -->|materialize()| df["pd.DataFrame (Canonical Schema)"]

    class hub,sub1,sub2,store,load,health,df default;
```
*Diagram Title: Live Bus Acquisition and Storage Pipeline*
Sources: `canlab/core/bus_hub.py:3-170`, `canlab/core/frame_store.py:1-185`, `canlab/core/bus_health.py:22-111`

---

## 3.1. BusHub, FrameStore & Bus Health

The core engine for live bus management centers around `BusHub` and `Subscription` objects [canlab/core/bus_hub.py:48-102](). Exactly one background thread calls `bus.recv()` on the underlying python-can interface [canlab/core/bus_hub.py:3-11](). Incoming frames are evaluated against registered triggers and distributed to subscriber queues without blocking [canlab/core/bus_hub.py:66-80](). 

Captured frames are drained by the GUI application [canlab/core/bus_hub.py:172-181]() and committed into `FrameStore`, which replaces slow pandas concatenation with preallocated NumPy arrays [canlab/core/frame_store.py:79-114](). Concurrently, `BusHealthMeter` tracks bus-off states, error frame counts, and rolling periodic message gaps [canlab/core/bus_health.py:22-111]().

For details, see [BusHub, FrameStore & Bus Health](#3.1).

Sources: `canlab/core/bus_hub.py:1-185`, `canlab/core/frame_store.py:1-183`, `canlab/core/bus_health.py:1-120`

---

## 3.2. Hardware Backends & Adapters

CanLab interfaces with physical networks through standard `python-can` backends, native serial protocol implementations (such as GVRET for SavvyCAN hardware), Panda devices, `gs_usb`, and `slcan` adapters. Variable-length CAN FD frames up to 64 bytes are supported natively, scaling payload columns dynamically [canlab/core/canfd.py:1-25](), while CAN ID utility functions handle standard 11-bit and extended 29-bit normalization.

For details, see [Hardware Backends & Adapters](#3.2).

Sources: `canlab/core/canfd.py:1-25`

---

## 3.3. Log Parsing & Import Formats

Offline analysis relies on `parse_log_file` dispatchers [tests/test_log_parsers.py:9-12]() that map diverse capture formats into CanLab's canonical DataFrame schema (`Timestamp, ID, Bus, DLC, Extended, B0..B7[..B63], Delta`) [canlab/core/frame_store.py:14-16](). Supported formats include SavvyCAN CSV [tests/test_log_parsers.py:22-38](), Linux `candump` logs [tests/test_log_parsers.py:50-62](), PCAP socketcan dumps [tests/test_log_parsers.py:65-94](), Vector BLF/ASC, MDF4 files, and openpilot `rlog` stores using cereal schemas.

For details, see [Log Parsing & Import Formats](#3.3).

Sources: `tests/test_log_parsers.py:1-129`

---

## 3.4. Capture Kit & Headless Logging

For long-term deployments, CanLab provides headless logging capabilities designed for Raspberry Pi and embedded Linux environments. This subsystem manages rotating CSV storage segments, systemd service integration, capture splitting, and external trigger marking via HTTP endpoints, keyboard shortcuts, or hardware GPIO inputs.

For details, see [Capture Kit & Headless Logging](#3.4).

Sources: `canlab/core/bus_hub.py:1-185`

---

```mermaid
graph TD
    classDef cls fill:#fff,stroke:#333,stroke-width:2px;

    subsystemInput["Raw CAN Frames"] -->|msg| busHub["BusHub._rx_loop()"]
    busHub -->|offer()| subQueue["Subscription._queue"]
    subQueue -->|drain()| frameStore["FrameStore.append_batch()"]
    
    frameStore -->|NumPy Buffer Check| ringBuffer["FrameStore._ts / _data / _id_code"]
    ringBuffer -->|materialize()| canonicalDF["pd.DataFrame Canonical Schema"]

    class busHub,subQueue,frameStore,ringBuffer,canonicalDF cls;
```
*Diagram Title: Data Flow from BusHub to Canonical FrameStore*
Sources: `canlab/core/bus_hub.py:66-181`, `canlab/core/frame_store.py:78-185`

---

