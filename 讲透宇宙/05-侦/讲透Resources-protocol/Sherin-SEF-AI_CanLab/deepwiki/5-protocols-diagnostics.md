<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 5 Protocols & Diagnostics · fetched 2026-11-16 -->

# Protocols & Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [canlab/core/obd2_pids.py](canlab/core/obd2_pids.py)
- [canlab/core/uds.py](canlab/core/uds.py)
- [canlab/tabs/diagnostics_tab.py](canlab/tabs/diagnostics_tab.py)
- [docs/analysis.html](docs/analysis.html)
- [docs/diagnostics.html](docs/diagnostics.html)
- [docs/exports.html](docs/exports.html)
- [docs/safety.html](docs/safety.html)
- [tests/test_obd2_pids.py](tests/test_obd2_pids.py)
- [tests/test_uds.py](tests/test_uds.py)

</details>



## Purpose & Scope

The **Protocols & Diagnostics** subsystem of CanLab enables active communication with Electronic Control Units (ECUs) rather than purely passive bus listening [docs/diagnostics.html:27-30](). This layer implements standardized automotive and industrial networking protocols—including ISO-TP, UDS, OBD-II, J1939, NMEA 2000, XCP, and DoIP—allowing engineers to query diagnostic trouble codes (DTCs), poll live PIDs, perform security access exchanges, and decode high-layer network traffic.

While active modification features across CanLab are guarded by the global `ARM TX` interlock [docs/safety.html:41-46](), standard diagnostic read requests (such as OBD-II polling and ISO-TP queries) execute without blocking on `ARM TX` under the assumption that they query rather than mutate ECU state [docs/safety.html:50-55](). Destructive services or state-changing routines require explicit confirmation [docs/diagnostics.html:52-57]().

```mermaid
graph TD
    subgraph "Natural Language Layer"
        A["ISO-TP Transport Segment"] --> B["UDS Diagnostic Scanner"]
        A --> C["OBD-II PID Poller"]
        D["J1939 Heavy Vehicle Bus"] --> E["Multi-Frame Reassembly"]
        F["NMEA 2000 Marine Network"] --> G["Canboat Decoder Tables"]
        H["XCP Calibration Protocol"] --> I["XCP Panel UI"]
        J["DoIP Transport Protocol"] --> K["DoIP Panel UI"]
    end

    subgraph "Code Entity Space"
        L["canlab/core/isotp.py"] --> M["ISOTPSession"]
        N["canlab/core/uds.py"] --> O["UDSScanner"]
        P["canlab/core/obd2_pids.py"] --> Q["PID_TABLE"]
        R["canlab/core/j1939.py"] --> S["decode_j1939"]
        T["canlab/core/multiframe.py"] --> U["reconstruct_multiframe"]
        V["canlab/tabs/widgets/xcp_panel.py"] --> W["XCPPanel"]
        X["canlab/tabs/widgets/doip_panel.py"] --> Y["DoIPPanel"]
    end
```

Sources: `docs/diagnostics.html:27-30`, `docs/safety.html:41-55`, `canlab/core/uds.py:12-30`, `canlab/tabs/diagnostics_tab.py:48-54`

---

## Diagnostic UI Workflow & Workers

The graphical interface for diagnostics is hosted within `DiagnosticsTab`, which organizes functions into sub-tabs covering OBD-II, deep UDS scans, service sweeps, security access, bus load, health, XCP, and DoIP [canlab/tabs/diagnostics_tab.py:38-55](). Background execution is managed via asynchronous QThreads (such as `UDSScanner`) that communicate with the UI thread through Qt signals to prevent interface freezes during timeout-heavy ECU sweeps [canlab/core/uds.py:130-141]().

```mermaid
graph TD
    subgraph "UI Component Space"
        UI["canlab/tabs/diagnostics_tab.py:DiagnosticsTab"] -->|Spawns Worker| Worker["canlab/core/uds.py:UDSScanner"]
        Worker -->|Emits Signals| Signals["pid_result / dtc_result / service_result"]
        Signals -->|Populates Widgets| Table["pid_table / dtc_text / uds_log"]
    end

    subgraph "Transport & Protocol Core"
        Worker -->|Uses Session| Trans["canlab/core/isotp.py:ISOTPSession"]
    end
```

Sources: `canlab/tabs/diagnostics_tab.py:19-55`, `canlab/core/uds.py:130-162`

---

## 5.1. ISO-TP, UDS & Security Access

ISO-TP (`canlab/core/isotp.py`) implements ISO 15765-2 network layer segmentation for diagnostic messages exceeding eight bytes, handling single frames, multi-frame flow control handshakes, separation time enforcement, and response reassembly [docs/diagnostics.html:36-40](). 

Unified Diagnostic Services (UDS, ISO 14229) are implemented in `canlab/core/uds.py`, providing services such as Diagnostic Session Control (`0x10`), ECU Reset (`0x11`), Read DTCs (`0x19`), and Read Data by Identifier (`0x22`) [canlab/core/uds.py:16-30](). Security Access (`0x27`) handles seed-and-key exchanges for unlocking protected ECU sessions using built-in or pluggable custom Python algorithms [docs/diagnostics.html:62-66]().

For details, see [ISO-TP, UDS & Security Access](#5.1).

Sources: `docs/diagnostics.html:36-74`, `canlab/core/uds.py:16-63`, `tests/test_uds.py:26-64`

---

## 5.2. OBD-II Support

OBD-II support (`canlab/core/obd2_pids.py`) encodes and decodes SAE J1979 Mode 01 PIDs using published formulas [canlab/core/obd2_pids.py:1-9](). The poller dynamically queries supported PID bitmasks across continuation windows and retrieves stored or pending diagnostic trouble codes via modes `03` and `07` [docs/diagnostics.html:75-81]().

For details, see [OBD-II Support](#5.2).

Sources: `docs/diagnostics.html:75-84`, `canlab/core/obd2_pids.py:1-14`, `tests/test_obd2_pids.py:36-54`

---

## 5.3. J1939 & NMEA 2000

Heavy-duty commercial vehicle and marine networking are supported via `canlab/core/j1939.py`, decoding 29-bit identifiers into Parameter Group Numbers (PGNs), Suspect Parameter Numbers (SPNs), Failure Mode Identifiers (FMIs), and DM1 active diagnostic trouble codes [docs/diagnostics.html:86-92](). Multi-frame messages (such as BAM broadcasts, RTS/CTS peer-to-peer sessions, and NMEA 2000 fast packets) are reassembled prior to decoding [docs/diagnostics.html:105-109]().

For details, see [J1939 & NMEA 2000](#5.3).

Sources: `docs/diagnostics.html:86-110`

---

## 5.4. XCP & DoIP

Universal Measurement and Calibration Protocol (XCP) and Diagnostics over Internet Protocol (DoIP) extend CanLab's diagnostic capabilities beyond classic CAN busses into Ethernet-backed ECU communication and memory calibration. These protocols feature dedicated interactive workspace panels embedded directly into the Diagnostics tab [canlab/tabs/diagnostics_tab.py:48-54]().

For details, see [XCP & DoIP](#5.4).

Sources: `docs/diagnostics.html:7`, `canlab/tabs/diagnostics_tab.py:48-54`

---

