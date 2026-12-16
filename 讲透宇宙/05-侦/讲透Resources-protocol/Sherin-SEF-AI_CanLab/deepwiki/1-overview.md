<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [canlab/core/state.py](canlab/core/state.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/reference.html](docs/reference.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/site_src/pages.py](docs/site_src/pages.py)
- [docs/tabs.html](docs/tabs.html)
- [tests/real_data/README.md](tests/real_data/README.md)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)

</details>



CanLab is a PyQt6 desktop workstation designed for CAN (Controller Area Network) bus reverse engineering [README.md:5-10, README.md:14-18]. It provides an offline analytical pipeline to load raw captures, discover message structures, isolate signal boundaries, verify physical values, and export standardized DBC databases [README.md:14-18, docs/index.html:27-38]. In addition to passive analysis, CanLab implements support for higher-layer diagnostic and calibration protocols (such as ISO-TP, UDS, OBD-II, J1939, XCP, and DoIP) [README.md:16-17].

Sources: `README.md:5-18`, `docs/index.html:27-38`

---

## 1. What is CanLab?

CanLab bridges raw hex logging and high-level signal decoding [README.md:14-18]. Built around a PyQt6 graphical interface [README.md:10], the application manages state through a process-wide `AppState` singleton [tests/test_smoke_mainwindow.py:31-33] and coordinates background telemetry via dedicated worker structures [canlab/mainwindow.py:60-110]. 

The core architecture revolves around three central pillars:
1. **Acquisition & Storage**: A single background receive thread (`BusHub`) feeds a capped NumPy-backed ring buffer (`FrameStore`), preventing UI starvation during high-rate bus traffic [canlab/mainwindow.py:96-100, canlab/core/state.py:43].
2. **Safety-Gated Transmission**: All active bus operations (injection, replay, fuzzing, gateway forwarding, and diagnostic requests) are gated by a global `ARM TX` interlock that is disarmed by default [README.md:50-58].
3. **Modular UI Framework**: Sixteen specialized tabs spanning capture, exploration, detection, definition, and bus operations offer deep inspection tools backed by automated heuristics [tests/test_smoke_mainwindow.py:72, docs/tabs.html:31-35].

Diagram: High-Level System Architecture
```mermaid
graph TD
    BusHw["Physical CAN Bus / vcan0"] -->|recv()| BusHub["canlab.core.bus_hub.BusHub"]
    BusHub -->|queue batch| FrameStore["canlab.core.frame_store.FrameStore"]
    FrameStore -->|materialize| AppState["canlab.core.state.AppState"]
    AppState -->|signals / frames_updated| MainWindow["canlab.mainwindow.MainWindow"]
    MainWindow -->|render| Tabs["canlab.tabs.*"]
```
Sources: `README.md:14-18`, `canlab/mainwindow.py:60-110`, `canlab/core/state.py:35-125`, `tests/test_smoke_mainwindow.py:72`

---

## 2. High-Level Architecture & Dataflow

The application lifecycle is anchored by `MainWindow`, which initializes global timers, side panel hosts, the menu structure, and the central tab widget [canlab/mainwindow.py:60-126]. Real-time data processing relies on decoupled threads to keep the PyQt6 graphical thread responsive [canlab/mainwindow.py:96-100].

- **Receive Pipeline**: Incoming frames from physical adapters or log parsers are ingested by `BusHub`, queued asynchronously, and drained periodically into `FrameStore` [canlab/mainwindow.py:96-100, canlab/core/state.py:43].
- **Transmit Pipeline**: Outbound frames pass through `canlab.core.safety` to verify the global `ARM TX` state before reaching underlying driver bindings [README.md:50-58, canlab/core/state.py:40-41].

Diagram: Receive and Transmit Dataflow
```mermaid
graph TD
    LogFiles["Log Files / Parsers"] -->|parse_log_file| AppStateLoad["AppState.load_frames()"]
    LiveAdapter["CAN Hardware / python-can"] -->|recv()| BusHubRx["canlab.core.bus_hub.BusHub"]
    BusHubRx -->|drain timer 250ms| AppStateAppend["AppState.append_rows()"]
    AppStateAppend --> FrameStore["canlab.core.frame_store.FrameStore"]
    FrameStore --> UIViews["PyQt6 Tables & Plots"]

    UserTransmit["User Action / Fuzzer / Replay"] --> SafetyCheck["canlab.core.safety.check_armed()"]
    SafetyCheck -->|Disarmed| Blocked["Drop Frame / Silent"]
    SafetyCheck -->|Armed| BusHubTx["BusHub.send()"]
    BusHubTx --> LiveAdapter
```
Sources: `README.md:50-58`, `canlab/mainwindow.py:96-100`, `canlab/core/state.py:43-156`, `canlab/core/log_parser:1-15`

---

## 3. Repository Layout & Entry Points

The codebase is organized into core processing engines, GUI panels, visualization tabs, and CLI utilities:
- `canlab/core/`: Analytical heuristics, protocol handlers (UDS, ISO-TP, J1939, OBD-II, XCP, DoIP), state management, frame storage, and MCP integration tools [README.md:16-17, docs/integrations.html:54-63].
- `canlab/ui/`: Design tokens, motion animators, custom widgets, and command palette mechanics [docs/tabs.html:31-35].
- `canlab/panels/`: Reusable dockable splitters including `IDPanel` and `InspectorPanel` [canlab/mainwindow.py:16-17, docs/tabs.html:35-37].
- `canlab/tabs/`: The 16 primary functional workspaces covering raw frames, sniffers, signal plots, DBC building, diagnostics, and AI assistance [tests/test_smoke_mainwindow.py:72, docs/tabs.html:31-124].
- `tests/`: Automated unit tests, smoke tests, and real-data acceptance suites [README.md:19-24, tests/test_smoke_mainwindow.py:1-6].

Primary console entry points defined in the package packaging include `canlab` (desktop GUI), `canlab-cli` (headless logging and processing), and `canlab-mcp` (Model Context Protocol server) [README.md:83-86, docs/integrations.html:64-75].

Sources: `README.md:16-86`, `canlab/mainwindow.py:16-38`, `docs/tabs.html:31-124`, `docs/integrations.html:54-75`

---

## 4. Child Pages & Detailed Documentation

For comprehensive technical specifications and step-by-step guides, refer to the child pages:
- [Getting Started & Installation](#1.1) — Installation methods, Python 3.11+ requirements, optional dependency groups, command-line entry points, and first capture walkthroughs [README.md:77-105].
- [Safety Model: ARM TX](#1.2) — The global transmit gate, disarmed-by-default interlocks across injection, replay, fuzzing, gateway, and diagnostic workers, along with worker registry and teardown procedures [README.md:40-64].

Sources: `README.md:40-105`

---

