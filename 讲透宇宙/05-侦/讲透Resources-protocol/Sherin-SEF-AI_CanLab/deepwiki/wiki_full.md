# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab.spec](canlab.spec)
- [canlab/core/timeseries_export.py](canlab/core/timeseries_export.py)
- [canlab/examples/plugins/hello_plugin.py](canlab/examples/plugins/hello_plugin.py)
- [canlab/examples/plugins/id_summary_exporter.py](canlab/examples/plugins/id_summary_exporter.py)
- [canlab/mcp_server.py](canlab/mcp_server.py)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [docs/install.html](docs/install.html)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_timeseries_export.py](tests/test_timeseries_export.py)

</details>



## Purpose and Scope

This document details the installation, environment configuration, dependency management, entry points, and initial capture execution for CanLab. It provides technical specifications for running CanLab from source, managing optional feature extras, configuring console entry points (`canlab`, `canlab-cli`, `canlab-mcp`), and executing a first capture using virtual or physical CAN hardware.

Sources: `pyproject.toml:1-53]`, `docs/install.html:1-105]()`

---

## Python 3.11+ Requirement & Source Installation

CanLab requires **Python 3.11** or newer [pyproject.toml:11](). Development and continuous integration are primarily targeted against Python 3.12 [docs/install.html:41](). 

### Setting Up a Development Environment

To install and run CanLab from source:

```bash
git clone https://github.com/Sherin-SEF-AI/CanLab.git
cd CanLab
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd canlab            # Switch to source root for relative imports
python3 main.py
```[docs/install.html:34-40]()

> [!NOTE]
> The source package expects execution from within the `canlab/` subdirectory (`cd canlab`) because module imports are relative to the package directory [docs/install.html:39-47](). Running `python3 canlab/main.py` from the repository root will result in `ModuleNotFoundError`.

Sources: `pyproject.toml:11]`, `docs/install.html:32-48]()`

---

## Optional Dependency Groups

CanLab features a modular architecture where core analysis, UI components, and basic decoding operate with zero optional dependencies. Advanced integration domains are encapsulated in optional dependency groups defined in `pyproject.toml`:

| Optional Group | Packages Included | Enabled Capabilities |
| :--- | :--- | :--- |
| `ai` | `anthropic`, `groq`, `openai` [pyproject.toml:30]() | Connects the **AI Engine** tab to commercial LLM providers [docs/install.html:63]() |
| `mdf` | `asammdf` [pyproject.toml:31]() | Native parsing of Vector MDF/MF4 logs from CANedge data loggers [docs/install.html:63]() |
| `rest` | `fastapi`, `uvicorn`, `pydantic` [pyproject.toml:32]() | Exposes the FastAPI loopback server and REST API endpoints [pyproject.toml:32]() |
| `mcp` | `mcp` [pyproject.toml:33]() | Runs the Model Context Protocol (MCP) server integration [pyproject.toml:33]() |
| `openpilot` | `pycapnp` [pyproject.toml:35]() | Enables decoding of comma.ai openpilot `rlog`/`qlog` files using embedded cereal schemas [pyproject.toml:35]() |
| `adapters` | `pyserial`, `gs_usb` [pyproject.toml:37]() | Unlocks `slcan` serial line drivers and `gs_usb` candleLight interfaces [pyproject.toml:37]() |
| `dev` | `pytest`, `ruff`, `httpx`, `pyinstaller`, `lupa`, `udsoncan`, `can-j1939` [pyproject.toml:38-40]() | Full testing, linting, bundling, and protocol compliance test suites |
| `demo` | `edge-tts` [pyproject.toml:42]() | Generates documentation demo videos and audio narration assets [pyproject.toml:41-42]() |

Sources: `pyproject.toml:29-43]`, `docs/install.html:60-64]()`

---

## Console Entry Points & CLI Subsystems

CanLab registers three distinct primary entry points under `[project.scripts]` in `pyproject.toml`:

```mermaid
title "CanLab Entry Point Architecture"
graph TD
    subgraph "CLI & Script Execution Space"
        E1["canlab"] -->|Invokes| M1["canlab.main:main"]
        E2["canlab-cli"] -->|Invokes| M2["canlab.cli:main"]
        E3["canlab-mcp"] -->|Invokes| M3["canlab.mcp_server:main"]
    end
    subgraph "Core Subsystems"
        M1 --> UI["PyQt6 MainWindow & GUI Shell"]
        M2 --> CLI["Headless Command-Line Subcommands"]
        M3 --> MCP["FastMCP Server & CanLabTools"]
    end
```

### 1. Main Graphical Workstation (`canlab`)
* **Target Function:** `canlab.main:main` [pyproject.toml:50]()
* **Description:** Initializes the Qt Application event loop, loads settings from `QSettings`, instantiates `MainWindow`, and starts the graphical user interface.

### 2. Command-Line Interface (`canlab-cli`)
* **Target Function:** `canlab.cli:main` [pyproject.toml:52]()
* **Description:** Provides headless utilities for log format conversion, ID extraction, signature detection, and automated database generation without launching the Qt event loop.

### 3. Model Context Protocol Server (`canlab-mcp`)
* **Target Function:** `canlab.mcp_server:main` [pyproject.toml:51]()
* **Description:** Acts as an MCP server bridging AI assistant clients (such as Claude Desktop or Claude Code) to `CanLabTools` [canlab/mcp_server.py:1-51](). It supports three execution modes [canlab/mcp_server.py:3-15]():
  * **Stdio (`canlab-mcp`)**: Standard input/output transport for local desktop assistants [canlab/mcp_server.py:5-7]().
  * **Streamable HTTP (`canlab-mcp --http --port 8766`)**: ASGI network service running over FastAPI/Starlette [canlab/mcp_server.py:8-10, 68-89]().
  * **Bridge Mode (`canlab-mcp --attach URL`)**: Translates stdio from an external client to an active HTTP instance running inside a live CanLab GUI session [canlab/mcp_server.py:11-15, 94-120]().

Sources: `pyproject.toml:49-53]`, `canlab/mcp_server.py:1-160]()`

---

## First Capture Walkthrough

To verify your installation without connecting physical hardware, you can instantiate a Linux virtual CAN (`vcan`) interface and hook it into CanLab via `socketcan` [docs/install.html:87-93]().

```mermaid
title "Virtual Bus Capture Data Flow"
graph LR
    VCAN["Linux vcan0 kernel interface"] -->|python-can SocketCAN| BusHub["canlab.core.bus_hub.BusHub"]
    BusHub --> RingBuffer["Bounded Ring Buffer / FrameStore"]
    RingBuffer --> GUI["PyQt6 Frames Table & Plots"]
```

### Step-by-Step Walkthrough

1. **Create and configure a virtual CAN interface (Linux):**
   ```bash
   sudo modprobe vcan
   sudo ip link add dev vcan0 type vcan
   sudo ip link set up vcan0
   ```[docs/install.html:88-90]()

2. **Generate synthetic traffic (Optional):**
   ```bash
   cangen vcan0 -g 5
   ```[docs/install.html:91]()

3. **Launch CanLab:**
   ```bash
   cd canlab
   python3 main.py
   ```[docs/install.html:39-40]()

4. **Connect via the GUI:**
   * Navigate to **Settings → CAN Adapters** to verify interface detection [docs/install.html:82-84]().
   * Select `socketcan` as the interface backend and `vcan0` as the channel [docs/install.html:92-93]().
   * Click **Connect** on the main toolbar to begin real-time frame ingestion into `BusHub` and `FrameStore`.

Sources: `docs/install.html:77-96]()`

---

## Packaging & PyInstaller Standalone Distribution

For environments lacking a Python interpreter, releases are bundled as self-contained binaries using PyInstaller via `canlab.spec` [canlab.spec:1-126](). 

The spec file handles complex binary dependencies, including native C extensions for Pillow (`_imaging.so`), compiled schemas for `pycapnp`, explicit submodules collection (`collect_submodules("canlab")`), and exclusion of heavy packages (like PyTorch or TensorFlow) to minimize binary footprint [canlab.spec:10-95]().

Sources: `canlab.spec:1-127]()`

---

# Page: Safety Model: ARM TX

# Safety Model: ARM TX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/candbpp_export.py](canlab/core/candbpp_export.py)
- [canlab/core/safety.py](canlab/core/safety.py)
- [canlab/core/safety_scanner.py](canlab/core/safety_scanner.py)
- [canlab/tabs/code_gen_tab.py](canlab/tabs/code_gen_tab.py)
- [tests/test_safety.py](tests/test_safety.py)
- [tests/test_tx_gate.py](tests/test_tx_gate.py)

</details>



## Purpose and Scope
This page details the global transmit (TX) safety architecture in CanLab. Nothing is transmitted onto a physical CAN bus or network socket unless explicitly enabled via the global "ARM TX" control; transmit is strictly disarmed by default [canlab/core/safety.py:1-8](). This mechanism prevents accidental vehicle bus flooding, uncontrolled actuator sweeps, or malformed frame injection during passive logging and analysis.

Sources: `canlab/core/safety.py:1-8`

---

## Core Architecture and State Management
The safety model is centered around module-level state managed within `canlab/core/safety.py` [canlab/core/safety.py:21-31](). Thread safety across GUI worker threads and background acquisition loops is enforced via a re-entrant lock (`_lock = threading.RLock()`) [canlab/core/safety.py:26]().

The internal state tracks three primary collections and flags:
* `_armed` (`bool`): Global boolean flag initialized to `False` [canlab/core/safety.py:27]().
* `_blocked_ids` (`set[int]`): Per-session set of arbitration IDs explicitly prohibited from transmission regardless of arm state [canlab/core/safety.py:12-17, 28]().
* `_workers` (`list`): Registry of active background transmission workers that must be immediately interrupted upon disarming [canlab/core/safety.py:30]().

| State Variable | Type | Default Value | Role |
| :--- | :--- | :--- | :--- |
| `_armed` | `bool` | `False` | Global gate for all bus output paths [canlab/core/safety.py:27]() |
| `_blocked_ids` | `set[int]` | `set()` | Blacklist for safety-critical arbitration IDs [canlab/core/safety.py:28]() |
| `_workers` | `list` | `[]` | Registry tracking active injection, replay, and scan loops [canlab/core/safety.py:30]() |

Sources: `canlab/core/safety.py:21-31`

---

## Transmission Interlocks and Validation Functions
All outgoing bus traffic routes through validation functions defined in `canlab/core/safety.py` [canlab/core/safety.py:1-8](). Before any driver method (`bus.send`) is invoked, the transmission pipeline checks both the global arm flag and the blocked-ID registry.

```python
def gated_send(bus, msg) -> None:
    """The single choke point for CAN transmit: check the gate, then send."""
    require_tx_allowed(getattr(msg, "arbitration_id", None))
    bus.send(msg)
```

The validation hierarchy operates through three primary entry points:
1. `is_armed() -> bool`: Returns the current state of the global TX gate under `_lock` protection [canlab/core/safety.py:43-46]().
2. `require_armed() -> None`: Raises `BusNotArmedError` if `is_armed()` is `False` [canlab/core/safety.py:67-74]().
3. `require_tx_allowed(arb_id) -> None`: Calls `require_armed()` and verifies that `arb_id` is absent from `_blocked_ids`, raising `BlockedIdError` if matched [canlab/core/safety.py:89-100]().

Diagram: Transmit Interlock Flow
```mermaid
graph TD
    Caller["Caller (Injection/Replay/Diagnostics)"] --> GatedSend["canlab.core.safety.gated_send(bus, msg)"]
    GatedSend --> CheckAllowed["canlab.core.safety.require_tx_allowed(arb_id)"]
    CheckAllowed --> CheckArmed["canlab.core.safety.require_armed()"]
    CheckArmed --> IsArmed{"is_armed() is True?"}
    IsArmed -- No --> RaiseNotArmed["Raise BusNotArmedError"]
    IsArmed -- Yes --> CheckBlocked{"arb_id in _blocked_ids?"}
    CheckBlocked -- Yes --> RaiseBlocked["Raise BlockedIdError"]
    CheckBlocked -- No --> BusSend["bus.send(msg)"]
```
Sources: `canlab/core/safety.py:43-107`, `tests/test_tx_gate.py:20-43`

---

## Worker Registry and Active Teardown
To ensure disarming the bus immediately terminates ongoing active operations (such as log replays, fuzzing campaigns, or actuator sweeps), `safety.py` maintains a worker registry [canlab/core/safety.py:9-18,121-145]().

When a background PyQt worker thread begins transmission, it registers itself via `register_tx_worker(self)` [canlab/core/safety_scanner.py:59](). When transmission concludes, it unregisters via `unregister_tx_worker(self)` [canlab/core/safety_scanner.py:100, 118]().

When `set_armed(False)` is triggered, `stop_all_tx_workers()` iterates over all registered worker instances and invokes their `.stop()` method [canlab/core/safety.py:48-58,136-145](). Observers registered via `add_observer(callback)` are subsequently notified of the state change [canlab/core/safety.py:59-65, 110-113]().

Diagram: Worker Disarm Teardown Sequence
```mermaid
sequenceDiagram
    participant UI as "MainWindow / Toolbar"
    participant Safety as "canlab.core.safety"
    participant Worker as "SafetyScanWorker / FuzzWorker"
    
    UI->>Safety: set_armed(False)
    Safety->>Safety: _armed = False, acquire(_lock)
    Safety->>Safety: stop_all_tx_workers()
    Safety->>Worker: w.stop()
    Worker->>Worker: set _abort = True, quit()
    Safety->>Safety: Notify observers list(_observers)
```
Sources: `canlab/core/safety.py:48-65, 121-146`, `canlab/core/safety_scanner.py:44-48, 59`

---

## Actuator Boundary Scanner Integration
Actuator boundary sweeps performed by `SafetyScanWorker` represent high-risk operations capable of modifying vehicle state [canlab/core/safety_scanner.py:1-10, 71-76](). `SafetyScanWorker` explicitly interlocks execution by checking `require_armed()` on every discrete step loop iteration [canlab/core/safety_scanner.py:77-82]().

```python
            try:
                require_armed()
            except BusNotArmedError as exc:
                self.error.emit(str(exc))
                return
```

If the global transmit gate is disarmed mid-sweep, the worker intercepts `BusNotArmedError`, emits an error signal, unregisters itself from the safety module, and halts execution without sending further frames [canlab/core/safety_scanner.py:77-105]().

Sources: `canlab/core/safety_scanner.py:15-121`, `tests/test_safety.py:51-117`

---

# Page: Application Shell & UI Framework

# Application Shell & UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/state.py](canlab/core/state.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [canlab/tabs/gateway_tab.py](canlab/tabs/gateway_tab.py)
- [canlab/tabs/obd_dashboard_tab.py](canlab/tabs/obd_dashboard_tab.py)
- [canlab/theme.py](canlab/theme.py)
- [canlab/ui/animations.py](canlab/ui/animations.py)
- [canlab/ui/tokens.py](canlab/ui/tokens.py)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)

</details>



## Purpose and Scope

The Application Shell & UI Framework forms the graphical container and event backbone of CanLab. Built upon `PyQt6`, the architecture separates the main application window chrome, the process-wide state singleton (`AppState`), a unified theming and token design scale, and modular workspace panels. 

This is a parent overview page. Detailed technical breakdowns are delegated to the following child pages:
- **MainWindow & Application State** ([MainWindow & Application State](#2.1)) — MainWindow construction, timers, menus/toolbars, `QSettings` persistence, `AppState` signals, DBC undo/redo history, and teardown logic [canlab/mainwindow.py:60-127]().
- **UI Toolkit: Widgets, Panels, Motion** ([UI Toolkit: Widgets, Panels, Motion](#2.2)) — `canlab/ui` and `canlab/panels` modules: workspace bars, side panels, ID and inspector panels, command palette, animations, design tokens, and compute workers [canlab/ui/tokens.py:1-94](), [canlab/ui/animations.py:13-116]().
- **Settings, Adapters & Hardware Setup** ([Settings, Adapters & Hardware Setup](#2.3)) — `SettingsDialog`, keyring-stored API keys, hardware adapter probing, multi-bus configurations, and privileged SocketCAN interfaces [canlab/mainwindow.py:71-83]().

---

## Architecture & Component Relationship

The graphical interface revolves around `MainWindow`, which instantiates central tab widgets, toolbars, and menus, while binding all components to the reactive `AppState` QObject instance [canlab/mainwindow.py:60-90](), [canlab/core/state.py:6-36]().

```mermaid
graph TD
    sub:UI["UI Framework Space"]
    win["MainWindow"] --> state["AppState"]
    win --> tabs["QTabWidget"]
    win --> tool["WorkspaceBar"]
    win --> panels["PanelHost & Side Panels"]
    
    sub:Core["Core Engine Space"]
    state --> store["FrameStore"]
    state --> hub["BusHub"]
    
    style win fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style state fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style store fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style hub fill:#262626,stroke:#3a3a3a,color:#e5e5e5
```
*Sources: [canlab/mainwindow.py:60-90](), [canlab/core/state.py:6-47]()*

---

## Core Shell Components

### MainWindow & AppState Integration
`MainWindow` acts as the primary PyQt window host (`QMainWindow`), managing timer intervals for frame rates (`_frame_rate_timer`) and live frame batch draining (`_drain_timer`) [canlab/mainwindow.py:60-101](). It synchronizes user actions with `AppState` [canlab/core/state.py:6-36](), a central `QObject` managing database states, active CAN buses, filter configurations, and inter-panel signals such as `id_selected`, `frames_updated`, and `can_connected` [canlab/core/state.py:7-18]().

For deep dives into window lifecycle, menu construction, and state persistence, see [MainWindow & Application State](#2.1).

Sources: [canlab/mainwindow.py:60-127](), [canlab/core/state.py:6-36]()

### UI Toolkit, Panels & Theming
The UI layer is structured around modular widgets and panels (`canlab/ui` and `canlab/panels`) [canlab/ui/tokens.py:1-21](). Visual styling follows a Blender-inspired dark-mode palette generated programmatically from the design tokens module (`canlab.ui.tokens`), ensuring consistent sizing, vertical rhythm, and contrast ratios [canlab/theme.py:1-12](), [canlab/ui/tokens.py:25-94](). Animation classes (`PulsingDot`, `SpinnerWidget`, `CountUpLabel`) handle visual feedback during live capture and compute tasks without blocking the main GUI thread [canlab/ui/animations.py:13-176]().

```mermaid
graph TD
    tokens["canlab/ui/tokens.py"] --> theme["canlab/theme.py"]
    theme --> qss["QSS Global Stylesheet"]
    qss --> widgets["canlab/ui/widgets.py"]
    widgets --> panels["canlab/panels/"]
    panels --> tabs["canlab/tabs/"]
    
    style tokens fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style theme fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style qss fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style widgets fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style panels fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style tabs fill:#262626,stroke:#3a3a3a,color:#e5e5e5
```
*Sources: [canlab/theme.py:1-52](), [canlab/ui/tokens.py:25-94]()*

For details on workspace bars, layout management, and animation controls, see [UI Toolkit: Widgets, Panels, Motion](#2.2).

Sources: [canlab/theme.py:1-52](), [canlab/ui/tokens.py:1-94](), [canlab/ui/animations.py:13-176]()

### Settings, Hardware Setup & Adapters
Hardware configuration and session persistence are managed via `SettingsDialog` and Qt's `QSettings` backend [canlab/mainwindow.py:71-83](). The application supports API key storage via system keyrings, multi-bus configurations, hardware adapter probing (`python-can`, `gs_usb`, `panda`, `slcan`), and privileged SocketCAN network interfaces [canlab/mainwindow.py:71-75]().

For details on adapter initialization and settings dialogs, see [Settings, Adapters & Hardware Setup](#2.3).

Sources: [canlab/mainwindow.py:71-126]()

---

# Page: MainWindow & Application State

# MainWindow & Application State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/canlab.png](canlab/canlab.png)
- [canlab/core/state.py](canlab/core/state.py)
- [canlab/logging_config.py](canlab/logging_config.py)
- [canlab/main.py](canlab/main.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [docs/assets/apple-touch-icon.png](docs/assets/apple-touch-icon.png)
- [docs/assets/favicon-32.png](docs/assets/favicon-32.png)
- [docs/assets/favicon.ico](docs/assets/favicon.ico)
- [docs/assets/favicon.svg](docs/assets/favicon.svg)
- [docs/assets/logo.png](docs/assets/logo.png)
- [docs/assets/logo.svg](docs/assets/logo.svg)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)

</details>



## Purpose & Scope

This leaf page details the implementation of CanLab's primary window shell (`MainWindow`) and the centralized application state manager (`AppState`). It covers `MainWindow` initialization, timer-driven live frame draining, menu and toolbar construction, persistent configuration handling via `QSettings`, process-wide event signaling through `AppState`, and clean teardown lifecycles.

Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:1](), `canlab/core/state.py` [canlab/core/state.py:1]()

---

## Application State Architecture (`AppState`)

CanLab manages global runtime variables, shared data models, and event channels through a process-wide singleton `AppState` subclass of `QObject` located in `canlab/core/state.py` [canlab/core/state.py:6](). Components and worker threads access this state via the `get_state()` helper function [canlab/core/state.py:6]().

### Core Signals and Event Bus

`AppState` defines numerous `pyqtSignal` declarations to decouple data producers (such as background capture threads, log parsers, or analysis engines) from UI views and plugins:

| Signal Name | Signature | Role / Description |
| :--- | :--- | :--- |
| `id_selected` | `pyqtSignal(str)` | Emitted when a CAN ID is selected in views. |
| `frames_loaded` | `pyqtSignal(int)` | Emitted when a log file or dataframe batch is loaded. |
| `can_connected` | `pyqtSignal(bool)` | Emitted when hardware/bus connection state changes. |
| `frames_updated` | `pyqtSignal()` | Emitted when new batch rows are appended to the `FrameStore`. |
| `bus_health_update` | `pyqtSignal(dict)` | Emitted with bus health telemetry snapshots. |
| `dbc_updated` | `pyqtSignal()` | Emitted when DBC definitions or signal mappings change. |

Sources: `canlab/core/state.py` [canlab/core/state.py:6-34]()

### Frame Storage and Bus Views

`AppState` encapsulates a `FrameStore` instance (`self._store`), exposing properties like `frames_df` for materialized canonical dataframes [canlab/core/state.py:110-120](). It also provides bus subscription management via `bus_view(owner, id_filter)` [canlab/core/state.py:126-140](), allowing independent tabs or diagnostics workers to receive filtered queues from the active `BusHub` without competing for raw frame delivery.

Sources: `canlab/core/state.py` [canlab/core/state.py:110-150]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        GS["get_state()"] --> AS["AppState"]
        AS --> FS["FrameStore self._store"]
        AS --> BH["BusHub bus_hub"]
        BH --> BV["bus_view(owner, id_filter)"]
        AS --> SIG["pyqtSignal frames_updated / can_connected"]
    end
    
    subgraph "Natural Language Space"
        GS -->|"Global Singleton Retrieval"| AS
        FS -->|"Canonical DataFrame Storage"| AS
        BH -->|"Live Hardware Acquisition"| AS
        BV -->|"Isolated Worker Queue"| AS
    end
```
Sources: `canlab/core/state.py` [canlab/core/state.py:6-150]()

---

## `MainWindow` Construction, Layout & Timers

`MainWindow` inherits from `QMainWindow` [canlab/mainwindow.py:60]() and coordinates the central workspace, toolbars, status bar, and background timers.

### Initialization Sequence

During `__init__`, `MainWindow` executes the following sequence:
1. Initializes title formatting via `_update_title()` [canlab/mainwindow.py:66-67]().
2. Obtains the global `AppState` via `get_state()` [canlab/mainwindow.py:69]().
3. Sets up timers (`_frame_rate_timer`, `_drain_timer`) [canlab/mainwindow.py:75-76]().
4. Constructs central widgets, toolbars, menus, and status bars [canlab/mainwindow.py:85-88]().
5. Restores window geometry and loads user configuration settings [canlab/mainwindow.py:90]().

Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:60-95]()

### Timer-Driven Live Draining

To prevent high-rate CAN traffic from starving the PyQt GUI thread, live frames received by background threads are buffered and drained periodically via a `QTimer`:

```python
        # Captured frames are handed from the receive threads to the GUI in
        # batches on a timer, so a busy bus cannot drive the UI update rate.
        self._drain_timer.setInterval(250)
        self._drain_timer.timeout.connect(self._drain_live_frames)
```
Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:96-100]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        RT["Bus Receive Thread"] -->|Queue Batch| BHUB["BusHub"]
        DT["_drain_timer QTimer"] -->|timeout()| DRAIN["_drain_live_frames()"]
        BHUB -->|drain()| DRAIN
        DRAIN -->|append_rows()| AS["AppState"]
        AS -->|frames_updated| UI["FramesTab / Widgets"]
    end

    subgraph "Natural Language Space"
        RT -->|"Thread-safe capture enqueue"| BHUB
        DT -->|"250ms periodic GUI tick"| DRAIN
        DRAIN -->|"Batch flush to state store"| AS
        AS -->|"UI redraw notification"| UI
    end
```
Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:96-100](), `canlab/core/state.py` [canlab/core/state.py:150-156]()

---

## Menus, Toolbars & QSettings Persistence

`MainWindow` builds a structured toolbar (`_build_toolbar`) [canlab/mainwindow.py:129]() and menu bar (`_build_menubar`) [canlab/mainwindow.py:87]() combining common file actions, bus operations, and view switchers.

### Persistent Configuration (`QSettings`)

Session settings, window geometry, active backend selections, and REST API ports are persisted using PyQt's `QSettings` abstraction under organization `"CanLab"` and application `"CanLab"`.

```python
        _st = settings()
        self._state.rest_api_port = int(_st.value(SettingsDialog.S_REST_PORT, 8765, int))
        self._state.vehicle_profile = _st.value(SettingsDialog.S_PROFILE, "generic", str)
        self._state.active_backend = _st.value(SettingsDialog.S_BACKEND, "python-can", str)
```
Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:102-106]()

Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:85-125]()

---

## DBC Undo/Redo & Signal State Synchronization

Signal database modifications, custom DBC imports, and manual signal additions within the DBC Builder tab (`DBCBuilderTab`) interact directly with `AppState` signal lists and cached `cantools` databases (`self._state.dbc_db`) [canlab/core/state.py:86](). Changes trigger `dbc_updated`, which invalidates cached decoders and updates dependent tabs like `SignalsTab`, `PlotTab`, and `TimelineTab`.

Sources: `canlab/mainwindow.py` [canlab/mainwindow.py:23](), `canlab/core/state.py` [canlab/core/state.py:37-42]()

---

## Close, Teardown & Resource Management

Proper cleanup of active worker threads, open bus connections, and C++ Qt objects prevents interpreter crashes during application exit. In test suites and production exits, `MainWindow.close()` and explicit resource termination ensure handlers are detached cleanly.

```python
@pytest.fixture(scope="module")
def window(app):
    from canlab.mainwindow import MainWindow
    w = MainWindow()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()
    gc.collect()
    app.processEvents()
```
Sources: `tests/test_smoke_mainwindow.py` [tests/test_smoke_mainwindow.py:30-44]()

Sources: `tests/test_smoke_mainwindow.py` [tests/test_smoke_mainwindow.py:30-44]()

---

# Page: UI Toolkit: Widgets, Panels, Motion

# UI Toolkit: Widgets, Panels, Motion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/signal_embedding.py](canlab/core/signal_embedding.py)
- [canlab/panels/id_panel.py](canlab/panels/id_panel.py)
- [canlab/panels/inspector_panel.py](canlab/panels/inspector_panel.py)
- [canlab/tabs/gateway_tab.py](canlab/tabs/gateway_tab.py)
- [canlab/tabs/obd_dashboard_tab.py](canlab/tabs/obd_dashboard_tab.py)
- [canlab/theme.py](canlab/theme.py)
- [canlab/ui/animations.py](canlab/ui/animations.py)
- [canlab/ui/command_palette.py](canlab/ui/command_palette.py)
- [canlab/ui/motion.py](canlab/ui/motion.py)
- [canlab/ui/side_panel.py](canlab/ui/side_panel.py)
- [canlab/ui/tokens.py](canlab/ui/tokens.py)
- [canlab/ui/widgets.py](canlab/ui/widgets.py)
- [canlab/ui/worker_pool.py](canlab/ui/worker_pool.py)
- [canlab/ui/workspace_bar.py](canlab/ui/workspace_bar.py)
- [tests/test_workspace_bar.py](tests/test_workspace_bar.py)

</details>



## Purpose and Scope

The `canlab/ui` and `canlab/panels` packages provide the graphical interface infrastructure for CanLab. This subsystem encompasses the Blender-inspired design token system, centralized theming (`canlab/theme.py`), the motion and animation framework with global execution gates (`canlab/ui/motion.py`), the workspace navigation bar (`canlab/ui/workspace_bar.py`), reusable feedback widgets (`canlab/ui/animations.py`), and real-time inspection panels (`canlab/panels/id_panel.py`, `canlab/panels/inspector_panel.py`). 

This layer avoids arbitrary numeric values in styling and layout, ensuring consistent vertical rhythm, safe thread lifecycles, and high performance during live CAN bus processing.

---

## Design Tokens & Theming

The application's visual language is modeled after Blender's interface: layered greys where nesting conveys depth rather than bounding lines, blue accents for selection, compact controls, and small corner radii [canlab/theme.py:3-6](). Status colors (green for connected/running, red for armed to transmit) are kept outside the chrome palette to preserve safety semantics.

All dimensions, spacing gaps, border radii, vertical layout heights, and font scales are centralized in `canlab.ui.tokens` [canlab/theme.py:8-11]().

### Token Scale Structure

* **Spacing (`SPACE`)**: Defines consistent gaps (`xs: 2`, `sm: 4`, `md: 6`, `lg: 10`, `xl: 16`) [canlab/ui/tokens.py:27]().
* **Shape (`RADIUS`)**: Standardizes corner rounding (`sm: 3`, `md: 5`, `lg: 8`) [canlab/ui/tokens.py:30]().
* **Vertical Rhythm (`HEIGHT`)**: Constrains row and control heights to multiples of a baseline (`row: 20`, `control: 22`, `bar: 26`, `header: 18`) [canlab/ui/tokens.py:35]().
* **Typography (`FONT`, `FAMILY_UI`, `FAMILY_MONO`)**: Separates proportional UI chrome fonts from fixed-width data fonts (`DejaVu Sans Mono`, `Liberation Mono`, `Consolas`) to ensure columns of hex align cleanly [canlab/ui/tokens.py:38-47]().
* **Palette (`CHROME`, `STATUS`, `SYNTAX`)**: Establishes window (`#1d1d1d`), panel (`#303030`), selection (`#4772b3`), and syntax highlighting colors [canlab/ui/tokens.py:56-87]().

```mermaid
graph TD
    subcode["Natural Language Space"]
    CodeSpace["Code Entity Space"]

    subcode -->|"Configures Palette"| TokenFile["canlab/ui/tokens.py"]
    subcode -->|"Applies Stylesheet"| ThemeFile["canlab/theme.py"]

    TokenFile -->|"CHROME & STATUS"| ThemeFile
    ThemeFile -->|"QSS Stylesheet"| MainWindow["canlab.mainwindow.MainWindow"]
    ThemeFile -->|"mono_font() / ui_font()"| Widgets["canlab.ui.widgets"]

    classDef default fill:#000000,stroke:#ffffff,stroke-width:1px,color:#ffffff;
```
*Sources: [canlab/theme.py:1-12](), [canlab/ui/tokens.py:1-87]()*

---

## Motion Architecture & Animation Gates

Qt stylesheets do not natively support transitions, so UI animations are driven by `QPropertyAnimation` and `QVariantAnimation` [canlab/ui/motion.py:1-3]() via `canlab/ui/motion.py`.

### The `Motion` Global Gates

To prevent visual stutter during heavy bus traffic and ensure tests execute deterministically without mid-transition screenshots, the `Motion` class provides centralized gating [canlab/ui/motion.py:16-28]():

* **Headless Mode (`_headless`)**: Automatically enabled when `os.environ.get("QT_QPA_PLATFORM") == "offscreen"`. Skips animations and applies end-states immediately [canlab/ui/motion.py:47-51]().
* **User Preference (`reduce`)**: Honors user accessibility settings to disable non-essential motion [canlab/ui/motion.py:45-51]().
* **Bus Activity Gate (`busy`)**: Automatically toggled via `Motion.set_capturing()` when a live capture stream is active. Decorative animations yield CPU cycles to the frame store and coalescers [canlab/ui/motion.py:22-24, 46]().
* **Critical Bypass (`critical=True`)**: Safety-critical indicators (such as the armed transmission glow or live connection pulse) bypass the `busy` restriction to maintain operator situational awareness [canlab/ui/motion.py:26-28]().

### Animation Primitives

* `animate(target, prop, to, ...)`: Replaces any existing animation on the target property, parented directly to the widget to prevent dangling references or segfaults upon destruction [canlab/ui/motion.py:68-113]().
* `interpolate(owner, start, end, setter, ...)`: Drives non-property attributes (e.g., splitter pane sizes or string counters) [canlab/ui/motion.py:116-151]().
* `SplitterAnimator`: Manages animated resizing of `QSplitter` panes while maintaining single-owner layout constraints [canlab/ui/motion.py:153-191]().

### Specialized Visual Components

* `SpinnerWidget`: A lightweight rotating arc rendered via `QPainter` for long-running worker tasks [canlab/ui/animations.py:13-52]().
* `PulsingDot`: A smooth alpha-oscillating indicator for live connection states [canlab/ui/animations.py:56-99]().
* `CountUpLabel`: A numeric label utilizing `QVariantAnimation` with `OutCubic` easing to count frame totals without timer drift [canlab/ui/animations.py:103-176]().

---

## Workspace Navigation Bar

The `WorkspaceBar` (`canlab/ui/workspace_bar.py`) replaces vertical tab strips or multi-row layouts with a single horizontal strip [canlab/ui/workspace_bar.py:1-11](). It groups the application's 16 tabs into five distinct operational workspaces [canlab/ui/workspace_bar.py:39-45]():

1. `CAPTURE`: `FRAMES`, `SNIFFER`, `SIGNALS`
2. `EXPLORE`: `PLOT`, `DASHBOARD`, `TIMELINE`, `INTELLIGENCE`
3. `DETECT`: `AUTO-RE`, `ML`, `AI`
4. `DEFINE`: `DBC`, `CODE`
5. `BUS`: `INJECTION`, `DIAGNOSTICS`, `OBD-II`, `GATEWAY`

```mermaid
graph TD
    subcode["Natural Language Space"]
    CodeSpace["Code Entity Space"]

    subcode -->|"Drives Tabs"| WorkspaceBarCls["canlab.ui.workspace_bar.WorkspaceBar"]
    subcode -->|"Scrollable Row"| StripCls["canlab.ui.workspace_bar._Strip"]
    subcode -->|"Animated Indicator"| UnderlineCls["canlab.ui.workspace_bar._Underline"]

    WorkspaceBarCls -->|"Manages"| StripCls
    StripCls -->|"Positions"| UnderlineCls
    WorkspaceBarCls -->|"Synchronizes Index"| QTabWidget["PyQt6.QtWidgets.QTabWidget"]

    classDef default fill:#000000,stroke:#ffffff,stroke-width:1px,color:#ffffff;
```
*Sources: [canlab/ui/workspace_bar.py:39-150]()*

The bar operates as an external controller observing a standard `QTabWidget`, listening to `currentChanged` signals and invoking `setCurrentIndex()` without subclassing `QTabWidget` [canlab/ui/workspace_bar.py:12-19](). Two independent `_Underline` instances track active workspace buttons and active tab buttons concurrently using geometry animations [canlab/ui/workspace_bar.py:52-75, 142-146]().

---

## Side Panels & Inspection

The UI layout embeds specialized side panels designed for real-time analysis without obstructing workspace views.

### IDPanel (`canlab/panels/id_panel.py`)

`IDPanel` maintains a vertical splitter containing two primary components [canlab/panels/id_panel.py:11-70]():
* **Loaded Sources List**: Displays active log files or connected bus streams with record counts [canlab/panels/id_panel.py:36-47, 84-87]().
* **CAN ID Tree (`QTreeWidget`)**: Hierarchically groups identifiers by bus index, displaying real-time message frequencies and cumulative frame counts [canlab/panels/id_panel.py:50-68, 118-139]().

To prevent excessive GUI thread load during high-frequency bus reception, update signals are routed through a `Coalescer` (250 ms window) which recalculates tree structures only when the signature of active IDs changes [canlab/panels/id_panel.py:72-80, 89-97]().

### InspectorPanel (`canlab/panels/inspector_panel.py`)

When an identifier is selected, `InspectorPanel` renders deep telemetry [canlab/panels/inspector_panel.py:13-90]():
* **Hex Dump**: Displays raw byte values across the last 10 frames (`B0`–`B7`) [canlab/panels/inspector_panel.py:44-53, 103-112]().
* **Byte Heatmap (`_ByteHeatmap`)**: Visualizes byte-level change rates using color intensity mapped via `QPainter` [canlab/panels/inspector_panel.py:56-63, 159-185]().
* **Byte Statistics**: Computes min, max, and mean values per byte column [canlab/panels/inspector_panel.py:65-75, 127-138]().
* **Suspected Type Badge**: Executes heuristic classification (`analyze_id`) to tag identifiers as `SENSOR`, `COUNTER`, `STATUS_FLAG`, or `DIAGNOSTIC` with dynamic color-coding [canlab/panels/inspector_panel.py:77-82, 140-156]().

---

## Worker Pool & Thread Lifecycle

Background operations (such as heuristic detectors, AI model queries, and batch file parsing) execute in separate `QThread` instances managed by `WorkerPool` (`canlab/ui/worker_pool.py`) [canlab/ui/worker_pool.py:9-18]().

```python
class WorkerPool:
    def add(self, worker):
        self._workers.append(worker)
        worker.finished.connect(lambda w=worker: self._discard(w))
        return worker

    def stop_all(self, timeout_ms: int = 5000) -> list:
        ...
```

The `stop_all()` method invokes graceful termination via `stop()`, `requestInterruption()`, and `quit()`, blocking up to `timeout_ms` before collecting stubborn threads to prevent interpreter segmentation faults during shutdown [canlab/ui/worker_pool.py:27-53]().

Sources:
* [canlab/theme.py:1-52]()
* [canlab/ui/tokens.py:1-87]()
* [canlab/ui/motion.py:1-191]()
* [canlab/ui/animations.py:13-176]()
* [canlab/ui/workspace_bar.py:39-150]()
* [canlab/panels/id_panel.py:11-163]()
* [canlab/panels/inspector_panel.py:13-185]()
* [canlab/ui/worker_pool.py:9-53]()

---

# Page: Settings, Adapters & Hardware Setup

# Settings, Adapters & Hardware Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/adapters.py](canlab/core/adapters.py)
- [canlab/core/ai_client.py](canlab/core/ai_client.py)
- [canlab/core/capture_split.py](canlab/core/capture_split.py)
- [canlab/core/gvret.py](canlab/core/gvret.py)
- [canlab/core/privileged.py](canlab/core/privileged.py)
- [canlab/core/sniffer.py](canlab/core/sniffer.py)
- [canlab/settings_dialog.py](canlab/settings_dialog.py)
- [canlab/tabs/ai_engine_tab.py](canlab/tabs/ai_engine_tab.py)
- [canlab/ui/adapter_dialog.py](canlab/ui/adapter_dialog.py)
- [canlab/ui/can_setup.py](canlab/ui/can_setup.py)
- [canlab/ui/status_button.py](canlab/ui/status_button.py)
- [canlab/ui/trim_dialog.py](canlab/ui/trim_dialog.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_adapters.py](tests/test_adapters.py)
- [tests/test_frame_rate.py](tests/test_frame_rate.py)
- [tests/test_privileged_setup.py](tests/test_privileged_setup.py)
- [tests/test_status_button.py](tests/test_status_button.py)

</details>



This page details the implementation of CanLab's configuration management (`SettingsDialog`), OS-secure credential storage via the system keyring, hardware adapter detection, multi-bus mapping, privileged SocketCAN kernel initialization, and the unified connection status interface.

---

## 1. Application Settings & Secure Credential Storage

CanLab separates non-sensitive configuration data (persisted across sessions via `QSettings`) from sensitive authentication secrets (stored securely in the host operating system's keyring backend). 

The settings dialog (`SettingsDialog`) provides a tabbed interface for managing AI provider configurations (Anthropic, OpenAI, Groq, and Ollama) and their respective model selections and API keys.

### Implementation and Data Flow
- **Non-Secret Configuration**: Managed via `QSettings("CanLab", "CanLab")` [canlab/settings_dialog.py:49-56] in user scope. This includes workspace state, window geometries, and general preferences.
- **Secret API Keys**: Managed via the python `keyring` library under the service name `"canlab"` [canlab/settings_dialog.py:16-22]. If the OS keyring is unavailable or locked, functions gracefully fall back or log warnings without crashing the session [canlab/settings_dialog.py:59-67].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Configuration & Secret Flow"]
        A["User Configures API Keys"] --> B["SettingsDialog UI"]
        C["AI Worker Execution"] --> D["Retrieve Secret"]
    end

    subgraph CodeEntitySpace ["Code Entities"]
        B --> E["save_api_key / save_openai_key [canlab/settings_dialog.py:70-101]()"]
        E --> F["keyring.set_password [canlab/settings_dialog.py:61]()"]
        D --> G["load_api_key / load_openai_key [canlab/settings_dialog.py:74-101]()"]
        G --> H["keyring.get_password [canlab/settings_dialog.py:75]()"]
    end
```
*Sources: [canlab/settings_dialog.py:1-124](), [tests/conftest.py:17-26]()*

---

## 2. Hardware Adapters & Probing Engine

Hardware communication relies on python-can backends wrapped by CanLab's adapter abstraction layer (`canlab/core/adapters.py`). An `Adapter` groups an interface name, channel specifier, bitrate, CAN FD parameters, and extra configuration keywords [canlab/core/adapters.py:37-49].

### Supported Interfaces and Probing
- **`INTERFACES` Registry**: Maps python-can interface strings (`socketcan`, `slcan`, `gs_usb`, `pcan`, `kvaser`, `vector`, `ixxat`, `gvret`, `virtual`, etc.) to `InterfaceInfo` metadata structures [canlab/core/adapters.py:51-108].
- **Detection Heuristics**: `detect_adapters()` merges results from `can.detect_available_configs()`, Linux sysfs network device scans (`_linux_can_netdevs()`), serial port enumeration (`_serial_ports()`), and USB vendor/product ID lookups (`KNOWN_USB`) [tests/test_adapters.py:55-83].
- **Live Probing**: `probe_adapter()` opens a candidate adapter in listen-only mode for a brief window (e.g., 0.5s) to verify stream receipt and collect active CAN IDs before committing the configuration [tests/test_adapters.py:115-141].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Adapter Setup & Validation Pipeline"]
        AA["User Opens Adapter Dialog"] --> AB["Selects Interface & Channel"]
        AC["Click Test Button"] --> AD["Verify Stream / Listen-Only Probe"]
    end

    subgraph CodeEntitySpace ["Code Entities"]
        AB --> BA["AdapterDialog [canlab/ui/adapter_dialog.py:23]()"]
        BA --> BB["INTERFACES map [canlab/core/adapters.py:51]()"]
        AC --> BC["probe_adapter [tests/test_adapters.py:131]()"]
        BC --> BD["can.Bus [tests/test_adapters.py:118]()"]
    end
```
*Sources: [canlab/core/adapters.py:1-115](), [canlab/ui/adapter_dialog.py:23-101](), [tests/test_adapters.py:1-146]()*

---

## 3. Privileged SocketCAN & OS Setup

Linux SocketCAN interfaces (`can0`, `vcan0`) require kernel-level configuration (such as bitrate specification and state transitions) that ordinary user processes cannot execute directly. CanLab implements an elevation wrapper (`canlab/core/privileged.py`) and an interactive setup dialog (`canlab/ui/can_setup.py`) to bridge this gap safely.

### Privileged Operations Flow
1. **State Inspection**: `interface_state(device)` parses `ip link` output to inspect whether a network device exists, its current operating state (`UP`/`DOWN`), active bitrate, and whether it is running in `LISTEN-ONLY` mode [tests/test_privileged_setup.py:103-131].
2. **Elevation Selection**: `elevation_method()` detects available desktop elevation tools in priority order (`pkexec`, graphical `askpass`, terminal wrapper `xterm`/`sudo`) [tests/test_privileged_setup.py:55-78].
3. **Command Execution**: `ensure_socketcan_up()` prompts the user with an explicit preview of the `ip link set` command before execution. CanLab never handles or stores user passwords [tests/test_privileged_setup.py:95-99].
4. **USB Permissions (udev)**: USB-based analyzers (e.g., CANalyst-II) are handled via custom `udev` rules assigning them to the `plugdev` group rather than making devices world-writable (`MODE="0666"`) [tests/test_privileged_setup.py:145-149].

```mermaid
graph LR
    A["Interface Down / Unconfigured"] --> B["ensure_socketcan_up [canlab/ui/can_setup.py:71]()"]
    B --> C["elevation_method [canlab/core/privileged.py]()"]
    C -->|pkexec / sudo| D["run_elevated [canlab/core/privileged.py]()"]
    D --> E["Kernel Bitrate Applied via ip link"]
    E --> F["Bus Ready for Capture"]
```
*Sources: [canlab/core/privileged.py](), [canlab/ui/can_setup.py:71-139](), [tests/test_privileged_setup.py:1-185]()*

---

## 4. Connection Status & System Overview

To eliminate fragmented connection indicators across status bars and toolbars, CanLab provides a unified status button (`ConnectionStatus`) [canlab/ui/status_button.py:46].

### Implementation Details
- **`Service` Dataclass**: Encapsulates state for key system components: `bus` (CAN bus hub), `mcp` (Model Context Protocol server), and `rest` (Loopback FastAPI REST API) [canlab/ui/status_button.py:34-44].
- **Dynamic Indicators**: The toolbar button displays a color-coded indicator dot (green when active, dim when idle) alongside a summary count of active services [canlab/ui/status_button.py:86-101].
- **Expanded Panel**: Clicking the button opens a popup menu containing detailed diagnostic rows for each service, showing channel strings, frame rates, and clipboard-copyable URLs (e.g., MCP server endpoints) [canlab/ui/status_button.py:130-198].

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Status Monitoring Architecture"]
        UA["Background Workers & Servers Update State"] --> UB["ConnectionStatus Button"]
        UC["User Clicks Button"] --> UD["Detailed Connection Panel Opens"]
    end

    subgraph CodeEntitySpace ["Code Entities"]
        UB --> DA["ConnectionStatus.set_service [canlab/ui/status_button.py:69]()"]
        DA --> DB["Service Dataclass [canlab/ui/status_button.py:34]()"]
        UD --> DC["ConnectionStatus._rebuild [canlab/ui/status_button.py:130]()"]
        DC --> DD["QWidgetAction Panel [canlab/ui/status_button.py:146]()"]
    end
```
*Sources: [canlab/ui/status_button.py:1-197](), [tests/test_status_button.py:1-96]()*

---

# Page: Capture & Bus I/O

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

# Page: BusHub, FrameStore & Bus Health

# BusHub, FrameStore & Bus Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/bus_health.py](canlab/core/bus_health.py)
- [canlab/core/bus_hub.py](canlab/core/bus_hub.py)
- [canlab/core/bus_load.py](canlab/core/bus_load.py)
- [canlab/core/frame_store.py](canlab/core/frame_store.py)
- [canlab/core/trigger.py](canlab/core/trigger.py)
- [canlab/ui/throttle.py](canlab/ui/throttle.py)
- [tests/test_bus_hub.py](tests/test_bus_hub.py)
- [tests/test_frame_store.py](tests/test_frame_store.py)

</details>



## Purpose and Scope
This section details the live capture and storage pipeline in CanLab. It covers the transition from multi-threaded raw bus polling to a single receive thread architecture managed by `BusHub`, the memory-efficient NumPy ring buffer implemented in `FrameStore`, the bit-rate and health analytics provided by `BusLoadMeter` and `BusHealthMeter`, and the real-time trigger and UI throttling infrastructure.

---

## 1. Single Receive Thread Design & `BusHub`

Historically, live-capture workers and diagnostic routines concurrently invoked `.recv()` on shared python-can bus instances. This led to non-deterministic message delivery, dropped frames, and disrupted ISO-TP transfer sessions. CanLab solves this via `BusHub` [canlab/core/bus_hub.py:1-16] and `Subscription` [canlab/core/bus_hub.py:48-56].

`BusHub` spawns exactly one background thread (`canlab-rx-{name}`) that executes the primary hardware read loop [canlab/core/bus_hub.py:134-136]. Consumers (such as the GUI capture table, loggers, or diagnostic workers) obtain a per-consumer view by calling `BusHub.subscribe()` [canlab/core/bus_hub.py:154-158]. 

Each `Subscription` maintains a thread-safe queue (`queue.Queue`) configured with a default capacity (`DEFAULT_QUEUE = 2000`) [canlab/core/bus_hub.py:51-53]. When incoming frames match the subscription's ID filter or predicate [canlab/core/bus_hub.py:36-46, 59-64], they are offered to the queue. If a consumer stalls, the queue drops the oldest frame (`queue.Full` handler) rather than blocking the receive thread [canlab/core/bus_hub.py:66-80].

Furthermore, `Subscription.send()` and `BusHub.send()` route through `gated_send`, making `BusHub` the single transmission choke point and interlock gate for the application [canlab/core/bus_hub.py:10-11, 28, 90-91, 166-169].

### Diagram: Receive Pipeline Architecture

```mermaid
graph TD
    HardwareBus["python-can bus object"] -->|"_rx_loop()"| BusHub["BusHub instance"]
    BusHub -->|"Filter & Offer"| Sub1["Subscription (Capture UI)"]
    BusHub -->|"Filter & Offer"| Sub2["Subscription (ISO-TP / Diag)"]
    BusHub -->|"Raw Rows"| Pending["_pending deque"]
    Pending -->|"drain()"| FrameStore["FrameStore"]
    Sub1 -->|"recv()"| UIWorker["UI / Table View"]
    Sub2 -->|"recv()"| DiagWorker["ISOTPSession"]
    Sub1 -.->|"send()"| GatedSend["gated_send() / safety.py"]
    GatedSend --> HardwareBus
```
*Sources: [canlab/core/bus_hub.py:1-185]*, `[canlab/core/safety.py:1-50]()`

Sources: `[canlab/core/bus_hub.py:1-185]()`, `[tests/test_bus_hub.py:1-185]()`

---

## 2. Capped NumPy Ring Buffer & `FrameStore`

The GUI formerly stored captured frames in a pandas DataFrame, appending new batches via `pd.concat`. This caused memory overhead to scale linearly with capture duration and triggered severe UI freezes during busy traffic bursts. `FrameStore` replaces this with preallocated NumPy arrays [canlab/core/frame_store.py:1-16].

`FrameStore` preallocates contiguous memory arrays for timestamps (`_ts`), time deltas (`_delta`), interned integer IDs (`_id_code`), bus identifiers (`_bus_code`), data length codes (`_dlc`), extended ID flags (`_ext`), and raw payload bytes (`_data`) [canlab/core/frame_store.py:79-88]. 

### Buffer Growth and Compaction
When capacity is exhausted (`self._n >= self._alloc`), `_grow_or_compact()` executes:
* If below the maximum cap (`DEFAULT_CAP = 500_000`), the array buffers double in size via `np.resize()` [canlab/core/frame_store.py:61, 90-104].
* If the cap is reached, the store drops the oldest 25% of records (`keep = (self._cap * 3) // 4`), shifts the remaining rows to the front, and rebuilds per-ID statistics without resizing allocations [canlab/core/frame_store.py:105-114].

```mermaid
graph TD
    Start["append() called"] --> CheckAlloc{"_n >= _alloc?"}
    CheckAlloc -- No --> Store["Write to NumPy arrays at index _n"]
    CheckAlloc -- Yes --> CheckCap{"_alloc < _cap?"}
    CheckCap -- Yes --> Grow["Double array size via np.resize()"]
    CheckCap -- No --> Compact["Drop oldest 25% and shift data"]
    Grow --> Store
    Compact --> Reindex["_reindex_stats()"]
    Reindex --> Store
```
*Sources: [canlab/core/frame_store.py:60-175]*

### Lazy Materialization and Incremental Stats
Consumers requesting a pandas DataFrame receive a view materialised from the underlying NumPy arrays on demand [canlab/core/frame_store.py:74-75, 186-230]. This materialisation is cached (`self._cached`) and marked dirty (`self._dirty = True`) only upon new appends [canlab/core/frame_store.py:74-77, 167]. Per-ID metrics (`IdStats`) such as count, frequency, and mean period are updated incrementally on each append, eliminating the need to rescan the entire log [canlab/core/frame_store.py:39-59, 124-140].

Sources: `[canlab/core/frame_store.py:1-383]`, `[tests/test_frame_store.py:1-179]()`

---

## 3. Bus Load, Health Metrics & Gap Detection

Bus monitoring is split between utilization calculations and error/anomaly tracking.

### `BusLoadMeter`
`BusLoadMeter` estimates bus utilization percentage over rolling windows [canlab/core/bus_load.py:1-17]. It computes bits per frame using a fixed standard overhead (`_FRAME_OVERHEAD_BITS = 47`) plus 8 bits per data byte (`dlc * 8`) [canlab/core/bus_load.py:13, 31]. The windowing interval is driven by caller-supplied frame timestamps (log time or wall-clock) rather than monotonic internal clocks, ensuring consistency across recorded and live streams [canlab/core/bus_load.py:4-6, 24-27].

### `BusHealthMeter`
`BusHealthMeter` composes `BusLoadMeter` and tracks additional bus fault indicators [canlab/core/bus_health.py:4-15]:
* **Error Frames**: Counts frames where python-can sets `is_error_frame = True` [canlab/core/bus_health.py:5, 48-55].
* **Bus-Off Events**: Detects socketCAN error-class bits (`CAN_ERR_BUSOFF = 0x00000040`) encoded in the error frame's arbitration ID [canlab/core/bus_health.py:18-20, 56-57].
* **Gap Detection**: Tracks per-ID last-seen timestamps and exponential moving average periods (`_periods`), flagging IDs that remain silent longer than three times their expected period (`check_gaps()`) [canlab/core/bus_health.py:38-42, 70-97].

Sources: `[canlab/core/bus_load.py:1-44]`, `[canlab/core/bus_health.py:1-119]()`

---

## 4. Trigger Evaluation & UI Throttling

### Trigger Evaluation
The trigger engine (`canlab/core/trigger.py`) evaluates incoming frames against user-defined rule dictionaries [canlab/core/trigger.py:1-13]. Rules specify target CAN IDs, byte offsets, comparison operators (`>`, `<`, `==`, `!=`, `&`, `>=`, `<=`), and target threshold values [canlab/core/trigger.py:5-12]. `evaluate_rule()` inspects the target data byte and returns a boolean match status, while `check_triggers()` returns all matching rules for a given frame [canlab/core/trigger.py:16-50].

### UI Throttling
High-frequency frame emissions can saturate PyQt6 event loops if connected directly to UI re-render slots. CanLab uses `Coalescer` (`canlab/ui/throttle.py`) to wrap bursty signals [canlab/ui/throttle.py:1-7]. Using a single-shot `QTimer` configured with a default interval (`DEFAULT_MS = 250`), `Coalescer.poke()` guarantees that downstream slots execute at most once per interval while ensuring trailing events are never dropped [canlab/ui/throttle.py:15-38].

Sources: `[canlab/core/trigger.py:1-50]`, `[canlab/ui/throttle.py:1-39]`

---

# Page: Hardware Backends & Adapters

# Hardware Backends & Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/canfd.py](canlab/core/canfd.py)
- [canlab/core/canid.py](canlab/core/canid.py)
- [canlab/core/capture_split.py](canlab/core/capture_split.py)
- [canlab/core/gvret.py](canlab/core/gvret.py)
- [canlab/core/panda_backend.py](canlab/core/panda_backend.py)
- [canlab/core/sniffer.py](canlab/core/sniffer.py)
- [canlab/sample_data/generate_sample.py](canlab/sample_data/generate_sample.py)
- [canlab/sample_data/sample_kona_drive.csv](canlab/sample_data/sample_kona_drive.csv)
- [canlab/ui/trim_dialog.py](canlab/ui/trim_dialog.py)
- [tests/fixtures/savvycan_real.csv](tests/fixtures/savvycan_real.csv)
- [tests/test_log_parsers.py](tests/test_log_parsers.py)

</details>



## Purpose and Scope
This page details the hardware acquisition stack and wire protocol adapters used in CanLab to interface with physical CAN buses. It covers standard `python-can` integrations (`gs_usb`, `slcan`, `socketcan`), the proprietary GVRET serial protocol codec, comma.ai Panda hardware interlocks, CAN FD payload scaling up to 64 bytes, and canonical CAN arbitration ID normalization.

---

## 1. Python-CAN Interfaces & Hardware Bridges
CanLab leverages the `python-can` library as its primary abstraction layer for standard host adapter hardware, supporting SocketCAN on Linux, `gs_usb` (CandleAdapter, USB2CAN), and `slcan` (serial-line CAN adapters like Lawicel). 

For custom or non-standard hardware that `python-can` does not natively cover, CanLab implements dedicated protocol adapters (such as GVRET and Panda) that mimic the standard `python-can` `Bus` interface (`recv()`, `send()`, `shutdown()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HW["PhysicalBus"]
        StdAdapters["StandardUSBAdapters"]
    end

    subgraph "CodeEntitySpace"
        PythonCan["can.interface.Bus"]
        GvretBus["GvretBus"]
        PandaBus["PandaBus"]
    end

    HW --> StdAdapters
    StdAdapters --> PythonCan
    HW --> GvretBus
    HW --> PandaBus
```
*Sources: [canlab/core/gvret.py:23-25](), [canlab/core/panda_backend.py:39-48]()

---

## 2. GVRET Serial Protocol & Codec Engine
GVRET (Global Vehicle Reverse Engineering Tool) is the native serial protocol used by hardware platforms such as the Macchina M2, EVTV CANDue, and ESP32RET builds. Because `python-can` lacks a built-in GVRET interface, CanLab implements a stateful codec and bus wrapper in `canlab/core/gvret.py`.

### Wire Format & Handshake
Communication over serial or TCP (such as WiFi-attached ESP32RET on port 23) begins by leaving text mode with `\xE7\xE7`, followed by a handshake sequence and bus parameter configuration [canlab/core/gvret.py:10-25]():

```python
# Command Constants
SOF = 0xF1
CMD_FRAME = 0x00
CMD_SETUP_CANBUS = 0x05
CMD_GET_DEVICE_INFO = 0x07
```
*Sources: [canlab/core/gvret.py:33-49]()

Helper functions construct byte payloads for device initialization and frame transmission:
* `baud_word(bitrate, enabled, listen_only)`: Encodes speed flags, bit 31 configuration, bit 30 enablement, and bit 29 listen-only mode [canlab/core/gvret.py:73-80]().
* `encode_setup(bitrate0, bitrate1, listen_only, enable1)`: Generates `F1 05` setup messages [canlab/core/gvret.py:83-90]().
* `encode_frame(arb_id, data, extended, bus)`: Packs outbound frames into the `F1 00` device command structure [canlab/core/gvret.py:103-113]().

### `GvretCodec` and `GvretFrame`
The `GvretCodec` class handles byte stream parsing, gracefully surviving partial reads and stream desynchronization by scanning for start-of-frame markers (`0xF1`) [canlab/core/gvret.py:131-182](). Decoded frames are emitted as `GvretFrame` instances containing timestamps, arbitration IDs, extended flags, data payloads, channel indices, and DLC values [canlab/core/gvret.py:115-129]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Stream["SerialStreamBytes"]
        Codec["GvretCodec.feed"]
        Parser["_parse_one"]
        FrameObj["GvretFrame"]
    end

    Stream --> Codec
    Codec --> Parser
    Parser --> FrameObj
```
*Sources: [canlab/core/gvret.py:131-156]()

---

## 3. comma.ai Panda Backend Integration
CanLab integrates with comma.ai Panda hardware via `canlab/core/panda_backend.py`, wrapping the underlying `panda` package to expose a compatible `recv`/`send`/`shutdown` interface for live workers [canlab/core/panda_backend.py:1-8]().

### `PandaBus` and Safety Modes
The `PandaBus` class manages bus initialization, bitrate configuration via `set_can_speed_kbps()`, and hardware safety modes [canlab/core/panda_backend.py:39-73]():

```python
safety_map = {
    "SAFETY_NOOUTPUT":   panda.Panda.SAFETY_NOOUTPUT,
    "SAFETY_ALLOUTPUT":  panda.Panda.SAFETY_ALLOUTPUT,
    "SAFETY_ELM327":     panda.Panda.SAFETY_ELM327,
}
```
*Sources: [canlab/core/panda_backend.py:65-69]()

If a user attempts to transmit frames while `PandaBus` is instantiated with `SAFETY_NOOUTPUT`, the `send()` method raises a `RuntimeError` rather than failing silently, preventing misconfiguration during injection, replay, or fuzzing [canlab/core/panda_backend.py:100-111](). Unparsed batches from `can_recv()` are buffered via `_FakeMessage` stand-ins to prevent dropped frames [canlab/core/panda_backend.py:27-37, 77-97]().

*Sources: [canlab/core/panda_backend.py:27-115]()

---

## 4. CAN FD Payload Handling
CanLab supports CAN FD (Flexible Data-rate) frames with variable payload lengths up to 64 bytes [canlab/core/canfd.py:1-5](). 

### DLC Mapping & Dynamic Data Columns
Because CAN FD uses non-linear DLC codes for payloads exceeding 8 bytes, `canlab/core/canfd.py` provides conversion tables and dynamic column selectors for DataFrames [canlab/core/canfd.py:8-25]():

```python
DLC_TO_LEN = {
    0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7,
    8: 8, 9: 12, 10: 16, 11: 20, 12: 24, 13: 32, 14: 48, 15: 64,
}
```
*Sources: [canlab/core/canfd.py:8-11]()

The function `columns_for_dataframe(df)` inspects the maximum `DLC` value within a capture slice to dynamically widen the displayed byte columns from classic `B0..B7` up to `B0..B63` [canlab/core/canfd.py:16-25]().

*Sources: [canlab/core/canfd.py:1-25]()

---

## 5. Canonical CAN ID Utilities
CanLab enforces strict arbitration ID normalization through `canlab/core/canid.py` to prevent string formatting bugs (such as incorrect `lstrip` behavior on low-valued IDs) [canlab/core/canid.py:1-11]().

### `normalize_id`
The `normalize_id(val)` function serves as the single source of truth across the application:
* Accepts integers, raw hex strings, or strings with `0x`/`0X` prefixes [canlab/core/canid.py:15-24]().
* Strips leading prefixes safely and parses hexadecimal values [canlab/core/canid.py:25-28]().
* Returns uppercase hex strings, zero-padded to a minimum width of 3 digits (e.g., `"0A6"`, `"260"`, `"18FEF100"`) [canlab/core/canid.py:4-22]().

*Sources: [canlab/core/canid.py:1-34]()

---

# Page: Log Parsing & Import Formats

# Log Parsing & Import Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [canlab/core/data/cereal/NOTICE.txt](canlab/core/data/cereal/NOTICE.txt)
- [canlab/core/data/cereal/car.capnp](canlab/core/data/cereal/car.capnp)
- [canlab/core/data/cereal/custom.capnp](canlab/core/data/cereal/custom.capnp)
- [canlab/core/data/cereal/deprecated.capnp](canlab/core/data/cereal/deprecated.capnp)
- [canlab/core/data/cereal/include/c++.capnp](canlab/core/data/cereal/include/c++.capnp)
- [canlab/core/data/cereal/log.capnp](canlab/core/data/cereal/log.capnp)
- [canlab/core/log_parser.py](canlab/core/log_parser.py)
- [canlab/core/openpilot_parser.py](canlab/core/openpilot_parser.py)
- [tests/test_openpilot_rlog.py](tests/test_openpilot_rlog.py)
- [tools/fetch_cereal.py](tools/fetch_cereal.py)

</details>



## Purpose and Scope
This page details the log parsing subsystem of CanLab (`canlab/core/log_parser.py` and `canlab/core/openpilot_parser.py`). The purpose of this module is to ingest heterogeneous CAN bus capture files from various hardware tools and logging frameworks, discard non-payload frames (such as error and remote frames), and normalize the data into a strict, unified canonical DataFrame schema [canlab/core/log_parser.py:1-15]().

---

## Canonical DataFrame Schema

Every log parser in CanLab converts raw traces into a pandas `pd.DataFrame` adhering to the canonical schema [canlab/core/log_parser.py:3-7](). 

### Schema Column Specifications
* **`Timestamp`**: Float seconds relative to the first recorded frame in the session.
* **`ID`**: Canonical uppercase hexadecimal string representation of the arbitration ID (e.g., `"0B4"`, `"18FEF100"`).
* **`Bus`**: Integer bus or channel index extracted via `_bus_index()` (e.g., `can0` maps to `0`) [canlab/core/log_parser.py:52-59]().
* **`DLC`**: Integer payload byte count [canlab/core/log_parser.py:5]().
* **`Extended`**: Boolean flag indicating 29-bit extended ID (`True`) vs 11-bit standard ID (`False`) [canlab/core/log_parser.py:5]().
* **`B0` through `B7` (and `B8..B{n-1}` for CAN FD)**: Floating-point values representing payload bytes. Absent bytes (when DLC is smaller than 8, or variable in CAN FD) are set to `np.nan` [canlab/core/log_parser.py:5-7]().
* **`Delta`**: Floating-point time elapsed in seconds since the previous frame with the exact same arbitration ID, computed via `_compute_delta()` [canlab/core/log_parser.py:7,99-100]().

Rows are constructed using `make_row()` and finalized via `_finish()`, which guarantees stable time sorting, correct column ordering, and integer/boolean type casting [canlab/core/log_parser.py:62-96]().

```mermaid
graph TD
    RawFile["Raw Log File"] --> Parser["Format-Specific Parser\n(savvycan, candump, rlog, mdf4)"]
    Parser --> MakeRow["make_row(ts, arb_id, extended, bus, data)"]
    MakeRow --> DictList["List of Row Dictionaries"]
    DictList --> Finish["_finish(rows)"]
    Finish --> Canonical["Canonical pd.DataFrame\n(Timestamp, ID, Bus, DLC, Extended, B0..B7, Delta)"]

    sub-graph "Sources: canlab/core/log_parser.py"
        Parser
        MakeRow
        Finish
        Canonical
    end
```
Sources: `canlab/core/log_parser.py:3-96`

---

## Parser Dispatch Architecture (`parse_log_file`)

The main entry point for file ingestion is `parse_log_file()` (and file-type identification helpers such as `is_openpilot_log()`). It inspects file extensions or headers and dispatches execution to the corresponding parser implementation.

```mermaid
graph TD
    Call["parse_log_file(filepath)"] --> CheckExt{"File Extension / Signature"}
    CheckExt -->|Extension .csv| Savvy["parse_savvycan_csv()\ncanlab/core/log_parser.py"]
    CheckExt -->|Extension .pcap / .pcapng| Pcap["parse_pcap()\ncanlab/core/log_parser.py"]
    CheckExt -->|Extension .blf / .asc| Vector["parse_vector()\ncanlab/core/log_parser.py"]
    CheckExt -->|Extension .mf4| MDF["parse_mdf4()\ncanlab/core/log_parser.py"]
    CheckExt -->|rlog / qlog / .bz2 / .zst| Openpilot["parse_rlog()\ncanlab/core/openpilot_parser.py"]

    Savvy --> Output["Canonical DataFrame"]
    Pcap --> Output
    Vector --> Output
    MDF --> Output
    Openpilot --> Output

    sub-graph "Sources: canlab/core/log_parser.py & canlab/core/openpilot_parser.py"
        Call
        Savvy
        Pcap
        Vector
        MDF
        Openpilot
    end
```
Sources: `canlab/core/log_parser.py:146-179`, `canlab/core/openpilot_parser.py:90-130`

---

## SavvyCAN & GVRET CSV Parser

SavvyCAN and GVRET CSV exports are processed by `parse_savvycan_csv()` [canlab/core/log_parser.py:146-179](). 

### Implementation Details
* **Parser Settings**: Uses `pd.read_csv()` with `index_col=False` to gracefully handle trailing commas written by SavvyCAN after the final data byte [canlab/core/log_parser.py:153-164]().
* **Timestamp Resolution**: Automatically detects whether the `Time Stamp` column is reported in integer microseconds or floating-point seconds by checking for decimal points [canlab/core/log_parser.py:176-179]().
* **Hex vs Decimal Detection**: The helper `_bytes_are_hex()` analyzes data tokens to determine if payload bytes are exported in hexadecimal (standard SavvyCAN format) or variable-width decimal format [canlab/core/log_parser.py:117-142]().

Sources: `canlab/core/log_parser.py:117-179`

---

## Openpilot Logs & Cereal Schemas

Openpilot capture logs (`rlog`, `qlog`, plain, `.bz2`, or `.zst`) are parsed by `canlab/core/openpilot_parser.py` using capnp event streams [canlab/core/openpilot_parser.py:1-22]().

### Cereal Schema Integration
* **Vendored Schemas**: The module bundles comma.ai's cereal definitions (`log.capnp`, `car.capnp`, `custom.capnp`, `deprecated.capnp`) under `canlab/core/data/cereal/` under the MIT License [canlab/core/data/cereal/NOTICE.txt:1-30]().
* **Compression Handling**: `read_bytes()` automatically detects compression formats (`bz2` headers `BZh` or zstandard magic bytes `\x28\xb5\x2f\xfd`) and decompresses the stream before feeding it to `capnp` [canlab/core/openpilot_parser.py:69-82]().
* **Transmitted Frame Filtering**: Pandas log captures record frames sent by openpilot itself (marked with `src` flags where `src & 0x80` is true). By default, `parse_rlog()` filters out these internal transmissions to isolate physical bus traffic, storing the dropped count in `df.attrs["sent_frames"]` [canlab/core/openpilot_parser.py:34-36,90-129]().
* **GPS Extraction**: `gps_reference()` extracts synchronized GPS data (`gpsLocationExternal` or `gpsLocation`) into `ReferenceSeries` aligned on the same monotonic clock as the CAN frames [canlab/core/openpilot_parser.py:132-156]().

Sources: `canlab/core/openpilot_parser.py:1-157`, `canlab/core/data/cereal/NOTICE.txt:1-31`

---

## Error Handling & Robustness

Across all parser implementations, data integrity is maintained via the following mechanisms:
* **Skipped Frames**: Error frames and remote transmission requests (RTR) contain no payload semantics and are systematically skipped by every parser, with the skipped count logged for diagnostic visibility [canlab/core/log_parser.py:9-10]().
* **Optional Dependencies**: Heavy or specialized parsers (such as `pycapnp` for openpilot logs, `zstandard` for zstd logs, or `asammdf` for MDF4 files) provide informative `RuntimeError` messages guiding users to install the appropriate optional extras (e.g., `pip install canlab[openpilot]`, `pip install canlab[mdf]`) [canlab/core/openpilot_parser.py:78-81,101-102]().

Sources: `canlab/core/log_parser.py:9-10`, `canlab/core/openpilot_parser.py:78-81,101-102`

---

# Page: Capture Kit & Headless Logging

# Capture Kit & Headless Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/capture_kit.py](canlab/core/capture_kit.py)
- [canlab/core/capture_split.py](canlab/core/capture_split.py)
- [canlab/core/capture_writer.py](canlab/core/capture_writer.py)
- [canlab/core/gvret.py](canlab/core/gvret.py)
- [canlab/core/sniffer.py](canlab/core/sniffer.py)
- [canlab/examples/capture-kit/README.md](canlab/examples/capture-kit/README.md)
- [canlab/examples/capture-kit/canlab-capture.service](canlab/examples/capture-kit/canlab-capture.service)
- [canlab/ui/trim_dialog.py](canlab/ui/trim_dialog.py)
- [tests/test_capture_kit.py](tests/test_capture_kit.py)

</details>



### Purpose and Scope
The Capture Kit and Headless Logging subsystem provides a robust, unattended background acquisition pipeline designed for deployment on resource-constrained embedded systems (such as a Raspberry Pi with a CAN HAT or any Linux box utilizing SocketCAN) [canlab/examples/capture-kit/README.md:1-10](). Operating strictly in a receive-only capacity (`listen-only`), the kit records raw CAN traffic into rotating SavvyCAN CSV segments, captures asynchronous event marks via keyboard, HTTP, or GPIO switches, and aggregates them into a canonical `.canlab` project archive [canlab/examples/capture-kit/README.md:3-9](), [canlab/core/capture_kit.py:1-20]().

---

## Architecture & Core Components

The headless logger centers around `CaptureSession` in `canlab/core/capture_kit.py`, which coordinates a background receive thread via `BusHub`, persistent disk logging via `SegmentWriter`, atomic annotations via `MarkFile`, and a lightweight circular buffer via `FrameStore` for real-time HTTP state introspection [canlab/examples/capture-kit/README.md:5-9](), [canlab/core/capture_kit.py:7-13]().

```mermaid
graph TD
    subgraph "Hardware / Driver Layer"
        SK[SocketCAN Interface] -->|Raw Frames| BH[BusHub canlab/core/bus_hub.py]
    end

    subgraph "Capture Kit Core (canlab/core/capture_kit.py)"
        BH -->|Drain Rows| CS[CaptureSession]
        CS -->|Write Batches| SW[SegmentWriter canlab/core/capture_writer.py]
        CS -->|Append Tail| FS[FrameStore canlab/core/frame_store.py]
        
        MK[Mark Sources: Stdin / HTTP / GPIO] -->|Events| MF[MarkFile]
        MF -->|Atomic Save| JS[marks.json]
    end

    subgraph "Storage & Interchange"
        SW -->|Rotating CSVs| SG[seg-0001.csv, seg-0002.csv]
        SG -->|Project Packaging| BPR[build_project]
        BPR -->|Output Archive| ZIP[drive.canlab.zip]
    end

    style CS fill:#f9f,stroke:#333,stroke-width:2px
    style SW fill:#f9f,stroke:#333,stroke-width:2px
    style BH fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 1: Capture Kit Data Flow and Component Architecture.*

Sources: `canlab/examples/capture-kit/README.md:3-8](), [canlab/core/capture_kit.py:7-13](), [canlab/core/capture_writer.py:1-12]()`

---

## Segment Rotation & Disk Management

To prevent unbounded memory consumption and avoid corrupting a single monolithic file during abrupt power losses (such as ignition shutdown), `SegmentWriter` splits data into bounded CSV segments [canlab/core/capture_writer.py:1-8]().

### SegmentWriter Implementation Details
`SegmentWriter` writes frames using the canonical SavvyCAN CSV specification (`format_savvycan_row`), ensuring complete compatibility with the desktop application and command-line interface [canlab/core/capture_writer.py:22-38]()`:

```python
class SegmentWriter:
    """Append rows to numbered CSV segments, rotating by count or by time."""
    def __init__(self, directory, prefix: str = "capture", *,
                 max_frames: int = 200_000, max_seconds: float = 600.0,
                 max_bytes: int | None = None, flush_every_s: float = 1.0):
        ...
```
* `max_frames`: Forces rotation once a segment accumulates a specified number of frames [canlab/core/capture_writer.py:44-49]().
* `max_seconds`: Rotates files based on temporal duration elapsed since the segment's first frame [canlab/core/capture_writer.py:44-50]().
* `flush_every_s`: Periodically flushes buffers and executes `os.fsync()` to guarantee durability on sudden unmounts or reboots [canlab/core/capture_writer.py:46-60](), [canlab/core/capture_writer.py:102-110]().
* Empty file cleanup: Discards empty terminal segments on close to avoid orphaned zero-byte CSV files [canlab/core/capture_writer.py:120-132]().

Sources: `canlab/core/capture_writer.py:1-132](), [tests/test_capture_kit.py:32-70]()`

---

## Multi-Modal Event Marking

The `MarkFile` class wraps an `AnnotationSet` to manage events atomically on disk [canlab/core/capture_kit.py:40-58](). It provides support for four primary actions: `begin`, `end`, `point`, and `toggle` [canlab/core/capture_kit.py:35-92]().

```mermaid
graph TD
    subgraph "Mark Interfaces"
        STD[stdin_marker] -->|Line Parse| MA[MarkFile.apply]
        HTTP[HTTP REST /mark] -->|JSON Payload| MA
        GPIO[gpiozero Pin Event] -->|Switch State| MA
    end

    subgraph "Core Marking Engine"
        MA -->|Validate Action| ACT{Action Type}
        ACT -->|begin/end/point/toggle| AN[AnnotationSet]
        AN -->|Atomic Write| TMP[marks.json.tmp]
        TMP -->|os.replace| FS[marks.json]
    end

    style MA fill:#f9f,stroke:#333,stroke-width:2px
    style AN fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 2: Multi-Modal Event Marking Pipeline.*

Sources: `canlab/core/capture_kit.py:35-105](), [tests/test_capture_kit.py:74-106]()`

### Marking Interfaces
1. **Stdin / Keyboard**: Allows interactive capture notes via console lines (e.g., typing `brake` or `brake on`) [canlab/examples/capture-kit/README.md:30-34](), [tests/test_capture_kit.py:124-133]().
2. **HTTP REST Endpoint**: Listens for HTTP POST requests containing JSON payloads (e.g., `{"label": "brake"}`) protected by an auto-generated token file (`X-API-Token`) [canlab/examples/capture-kit/README.md:35-50]().
3. **GPIO Switches**: Integrates via `gpiozero` to monitor physical buttons tied to ground, generating marks for the duration a pin is held active [canlab/examples/capture-kit/README.md:58-67]().

Sources: `canlab/examples/capture-kit/README.md:30-67](), [canlab/core/capture_kit.py:35-105]()`

---

## Systemd Integration & Service Deployment

Because the capture kit runs with standard user privileges (`User=pi`), network interfaces like `can0` must be brought up prior to execution [canlab/examples/capture-kit/canlab-capture.service:7-12]()]. This is achieved using systemd `AmbientCapabilities` (`CAP_NET_ADMIN`) configured directly on the service unit file `canlab-capture.service` [canlab/examples/capture-kit/canlab-capture.service:8-23]()]:

```ini
[Unit]
Description=CanLab capture kit
After=network.target

[Service]
Type=simple
User=pi
Group=pi
WorkingDirectory=/home/pi/captures
AmbientCapabilities=CAP_NET_ADMIN
ExecStartPre=/usr/sbin/ip link set can0 up type can bitrate 500000 listen-only on
ExecStart=/home/pi/.local/bin/canlab-cli capture \
    --interface socketcan --channel can0 --bitrate 500000 \
    --http 8765 --http-host 0.0.0.0 --token-file /home/pi/.canlab/kit-token \
    --gpio 17=brake
KillSignal=SIGINT
TimeoutStopSec=60
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Sources: `canlab/examples/capture-kit/canlab-capture.service:1-35]()`

---

## Capture Splitting & Trimming

Once raw captures are transferred to the desktop workstation, analysis often requires isolating specific temporal regions or subsets of frames. This functionality is implemented in `canlab/core/capture_split.py` and surfaced via `TrimDialog` [canlab/core/capture_split.py:1-16](), [canlab/ui/trim_dialog.py:1-19]()].

Supported split modes include:
* **Time window**: Relative or absolute timestamps (`split_by_time`) [canlab/core/capture_split.py:66-78]()].
* **Frame indices**: Slicing by exact row position ranges (`split_by_frames`) [canlab/core/capture_split.py:80-88]()].
* **Percentage**: Splitting proportional blocks of the capture (`split_by_percent`) [canlab/core/capture_split.py:90-100]()].
* **Arbitration IDs**: Filtering specific CAN IDs or ranges (e.g., `100-1FF`, `split_by_ids`) [canlab/core/capture_split.py:102-110]()].
* **Bus Index**: Isolating traffic originating from a specific hardware channel (`split_by_bus`) [canlab/core/capture_split.py:112-118]()].

Sources: `canlab/core/capture_split.py:1-164](), [canlab/ui/trim_dialog.py:1-166]()`

---

# Page: Analysis & Reverse-Engineering Engines

# Analysis & Reverse-Engineering Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/checksum_guesser.py](canlab/core/checksum_guesser.py)
- [canlab/core/counter_checksum_detector.py](canlab/core/counter_checksum_detector.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [tests/test_heuristics.py](tests/test_heuristics.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the offline heuristics, statistical engines, machine learning tools, and AI assistant integrations within CanLab that transform raw CAN frames into structural signal hypotheses, decodable databases, and anomaly alerts. 

The analysis framework operates across multiple abstraction layers, moving from byte-level pattern matching (counters and checksums) to cross-message correlation, embedding classification, and large-language-model-assisted reverse engineering. 

For deep technical details, implementations, and algorithmic specifics, refer to the respective child pages:
- Detector Heuristics: See [Detector Heuristics](#4.1)
- Signal Analysis, Correlation & Calibration: See [Signal Analysis, Correlation & Calibration](#4.2)
- ML Intelligence & Anomaly Detection: See [ML Intelligence & Anomaly Detection](#4.3)
- AI Assistant Engine: See [AI Assistant Engine](#4.4)

Sources: `canlab/tabs/auto_re_tab.py:1-45` [canlab/tabs/auto_re_tab.py:1-45]()

---

## 4.1 Detector Heuristics
The heuristic engine inspects raw message streams to automatically discover rolling counters, verification checksums, high-entropy bit boundaries, flag distributions, and multiplexed structures. The core logic is initiated via the `AutoRETab` widget (`canlab/tabs/auto_re_tab.py`), which delegates heavy computations to background threads using `ComputeWorker` [canlab/tabs/auto_re_tab.py:27-99]().

```mermaid
graph TD
    sub5["User Action"] --> node1["AutoRETab._run_counter_checksum"]
    node1 --> node2["ComputeWorker"]
    node2 --> node3["detect_counters_and_checksums"]
    node3 --> node4["_detect_counter_byte"]
    node3 --> node5["_detect_checksums_vectorized"]
    node5 --> node6["guess_checksum"]
```
Sources: `canlab/tabs/auto_re_tab.py:27-99` [canlab/tabs/auto_re_tab.py:27-99](), `canlab/core/counter_checksum_detector.py:32-76` [canlab/core/counter_checksum_detector.py:32-76](), `canlab/core/checksum_guesser.py:34-51` [canlab/core/checksum_guesser.py:34-51]()

For full details on checksum guessing, entropy boundaries, bit flags, value tables, multiplexer detection, and the diff engine, see [Detector Heuristics](#4.1).

---

## 4.2 Signal Analysis, Correlation & Calibration
Once basic byte roles are identified, CanLab evaluates temporal characteristics, value distributions, and inter-signal relationships. The signal analyzer (`canlab/core/signal_analyzer.py`) and correlation engine (`canlab/core/correlation_engine.py`) measure statistical dependencies across distinct message IDs and external reference logs (such as GPS trajectories).

```mermaid
graph TD
    sub6["Raw DataFrame"] --> node7["signal_analyzer.analyze_id"]
    node7 --> node8["correlation_engine.correlate_id_pair"]
    node8 --> node9["_align"]
    node7 --> node10["signal_classifier.classify_message_type"]
```
Sources: `canlab/core/counter_checksum_detector.py:1-12` [canlab/core/counter_checksum_detector.py:1-12](), `tests/test_heuristics.py:12-33` [tests/test_heuristics.py:12-33]()

For details on `signal_analyzer`, correlation routines, change detectors, reference series integration, and value reversing dialogs, see [Signal Analysis, Correlation & Calibration](#4.2).

---

## 4.3 ML Intelligence & Anomaly Detection
Machine learning components categorize message semantics, build vector embeddings of bus traffic, and run real-time anomaly detection. These engines operate safely with NaN handling to prevent propagation failures on sparse or missing frames during live monitoring or intelligence tab reviews.

For details on the signal classifier, embedding spaces, anomaly detectors, and live watch monitoring, see [ML Intelligence & Anomaly Detection](#4.3).

Sources: `tests/test_heuristics.py:12-17` [tests/test_heuristics.py:12-17]()

---

## 4.4 AI Assistant Engine
The AI Assistant engine integrates external LLM providers (Anthropic, OpenAI, Groq, and Ollama) via asynchronous worker streaming (`AIWorker`). It constructs comprehensive prompts incorporating statistical summaries, frame metrics, and ML pre-analysis outputs, allowing users to query bus structures directly within the AI Engine tab while maintaining local memory persistence.

For details on prompt assembly, model backends, streaming mechanics, and the AI Engine tab, see [AI Assistant Engine](#4.4).

---

# Page: Detector Heuristics

# Detector Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/auto_dbc.py](canlab/core/auto_dbc.py)
- [canlab/core/bit_flags.py](canlab/core/bit_flags.py)
- [canlab/core/block_detector.py](canlab/core/block_detector.py)
- [canlab/core/checksum_guesser.py](canlab/core/checksum_guesser.py)
- [canlab/core/checksums.py](canlab/core/checksums.py)
- [canlab/core/counter_checksum_detector.py](canlab/core/counter_checksum_detector.py)
- [canlab/core/diff_engine.py](canlab/core/diff_engine.py)
- [canlab/core/entropy_boundary.py](canlab/core/entropy_boundary.py)
- [canlab/core/mcp_tools.py](canlab/core/mcp_tools.py)
- [canlab/core/mux_detector.py](canlab/core/mux_detector.py)
- [canlab/core/periodicity.py](canlab/core/periodicity.py)
- [canlab/core/signal_classifier.py](canlab/core/signal_classifier.py)
- [canlab/core/value_tables.py](canlab/core/value_tables.py)
- [tests/real_data/acceptance_new_sources.py](tests/real_data/acceptance_new_sources.py)
- [tests/test_bit_flags_and_enums.py](tests/test_bit_flags_and_enums.py)
- [tests/test_block_detector.py](tests/test_block_detector.py)
- [tests/test_checksums.py](tests/test_checksums.py)
- [tests/test_heuristics.py](tests/test_heuristics.py)
- [tests/test_j1939_dm1.py](tests/test_j1939_dm1.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)
- [tests/test_mux.py](tests/test_mux.py)

</details>



## Purpose and Scope

This page documents the offline analysis heuristics implemented in CanLab to transform raw CAN bus frames into structured signal hypotheses. These heuristics execute across captured DataFrames to detect rolling counters, validate checksums, compute byte entropy and periodicity, isolate single-bit flags, infer categorical value tables, identify multiplexed payloads, and discover repeated message blocks or state differences. All routines operate without transmitting data on the bus.

Sources: `canlab/core/counter_checksum_detector.py`, `canlab/core/checksum_guesser.py`, `canlab/core/block_detector.py`, `canlab/core/mux_detector.py`, `canlab/core/bit_flags.py`, `canlab/core/value_tables.py`

---

## 1. Counter and Checksum Auto-Detection

The counter and checksum engine evaluates each unique message ID to identify rolling counters and error-checking fields. 

Counters are evaluated using `_counter_score()` and `_detect_counter_byte()` in `canlab/core/counter_checksum_detector.py`, tracking increment rates across entire bytes or nibbles (`nibble_lo_counter`, `nibble_hi_counter`) with a threshold defined by `COUNTER_MATCH` [canlab/core/counter_checksum_detector.py:19-70](). 

Checksum detection utilizes a vectorized approach via `_detect_checksums_vectorized()` in `canlab/core/counter_checksum_detector.py` to construct an $(N, 8)$ byte matrix and evaluate algorithms (`XOR8`, `SUM8`, `NIBBLE_SUM`, `HYUNDAI_XOR`) against varying payloads without per-row Python loops [canlab/core/counter_checksum_detector.py:75-128]().

```mermaid
graph TD
    A["RawDataFrame"] --> B["_id_matrices"]
    B --> C["_counter_score"]
    B --> D["_detect_checksums_vectorized"]
    C --> E["CounterResults"]
    D --> F["ChecksumResults"]
    
    subD["Code Entity Space"]
    style subD fill:none,stroke:none
```
*Figure 1: Counter and Checksum Detection Pipeline mapping to `canlab/core/counter_checksum_detector.py` functions.*

Sources: `canlab/core/counter_checksum_detector.py`

---

## 2. Checksum Guesser and Library

When a specific candidate byte is targeted for checksum identification, `guess_checksum()` in `canlab/core/checksum_guesser.py` evaluates algorithms defined in `canlab/core/checksums.py` (such as `hyundai_crc8`) [canlab/core/checksum_guesser.py:34-98](). 

To prevent false positives on short captures, the guesser enforces a chronological train/validate split (`TRAIN_RATIO = 0.70`, `MIN_FRAMES = 50`), requiring validation accuracy above `MATCH_THRESHOLD` (0.90) [canlab/core/checksum_guesser.py:15-18](). Constant bytes with zero variance are explicitly filtered out to avoid trivial padding matches [canlab/core/checksum_guesser.py:53-56]().

Sources: `canlab/core/checksum_guesser.py`, `canlab/core/checksums.py`

---

## 3. Entropy Boundaries and Periodicity

Message classification and boundary detection rely on information entropy and timing analysis. Entropy boundaries evaluate the uncertainty of byte values across frames, while periodicity engines assess transmission regularity.

```mermaid
graph TD
    A["FrameStream"] --> B["periodicity.py"]
    A --> C["entropy_boundary.py"]
    B --> D["CyclicVsEventClassification"]
    C --> E["ByteEntropyBits"]
    
    subNLP["Natural Language Space to Code Entity Space"]
    style subNLP fill:none,stroke:none
```
*Figure 2: Periodicity and Entropy Mapping across detection modules.*

Sources: `canlab/core/periodicity.py`, `canlab/core/entropy_boundary.py`, `canlab/core/signal_classifier.py`

---

## 4. Bit Flags and Value Tables (Enums)

Standard per-byte analysis often misses binary switches or sparse state enumerations. 

- **Bit Flags**: `detect_flags_for_id()` in `canlab/core/bit_flags.py` scans individual bits for low toggle rates (`MAX_TOGGLE_RATE = 0.10`) and sustained run lengths (`MIN_MEAN_RUN = 4`), grouping adjacent synchronized bits into multi-bit packed fields [canlab/core/bit_flags.py:27-147]().
- **Value Tables**: `infer_enum_for_byte()` in `canlab/core/value_tables.py` identifies enumerated fields by checking for low distinct state counts (`MAX_STATES = 16`), sparse range coverage, and long hold runs (`MIN_MEAN_RUN = 3`), converting valid states into DBC-compatible value maps via `enum_to_signal()` [canlab/core/value_tables.py:24-151]().

Sources: `canlab/core/bit_flags.py`, `canlab/core/value_tables.py`

---

## 5. Multiplexer Detection

Multiplexed messages (where payload definitions shift depending on a selector byte) are analyzed using `detect_multiplexer()` in `canlab/core/mux_detector.py` [canlab/core/mux_detector.py:31-94](). 

The heuristic calculates overall variance versus within-group variance conditioned on each potential selector byte, measuring variance reduction to identify the active mode selector and active payload byte indices per mode [canlab/core/mux_detector.py:55-90]().

Sources: `canlab/core/mux_detector.py`

---

## 6. Block Detector and Diff Engine

To process consecutive identifier ranges sharing structural layouts (such as battery cell telemetry blocks), `detect_blocks()` in `canlab/core/block_detector.py` groups adjacent IDs with matching DLC and transmission rates [canlab/core/block_detector.py:1-85](). 

It evaluates role consistency across members (`_roles()`) and proposes shared field layouts (`FieldProposal`), converting them into batch signal definitions via `block_to_signals()` [canlab/core/block_detector.py:125-184](). Additionally, the diff engine (`canlab/core/diff_engine.py`) compares capture states or message streams to isolate changing bits and payloads during active reverse engineering sessions.

Sources: `canlab/core/block_detector.py`, `canlab/core/diff_engine.py`

---

# Page: Signal Analysis, Correlation & Calibration

# Signal Analysis, Correlation & Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/calibrate_refine.py](canlab/core/calibrate_refine.py)
- [canlab/core/change_detector.py](canlab/core/change_detector.py)
- [canlab/core/correlation_engine.py](canlab/core/correlation_engine.py)
- [canlab/core/openpilot_export.py](canlab/core/openpilot_export.py)
- [canlab/core/reference_calibrate.py](canlab/core/reference_calibrate.py)
- [canlab/core/reference_series.py](canlab/core/reference_series.py)
- [canlab/core/signal_analyzer.py](canlab/core/signal_analyzer.py)
- [canlab/core/value_reverse.py](canlab/core/value_reverse.py)
- [canlab/tabs/dashboard_tab.py](canlab/tabs/dashboard_tab.py)
- [canlab/ui/calibrate_dialog.py](canlab/ui/calibrate_dialog.py)
- [tests/test_calibrate_dialog.py](tests/test_calibrate_dialog.py)
- [tests/test_calibrate_refine.py](tests/test_calibrate_refine.py)
- [tests/test_reference_calibrate.py](tests/test_reference_calibrate.py)
- [tests/test_reference_series.py](tests/test_reference_series.py)

</details>



## Purpose and Scope
This page details CanLab's offline analysis and reverse-engineering engines implemented across `canlab/core/` and `canlab/ui/`. While reference-free heuristics (entropy, checksum guessing, statistical profiling) surface candidate byte offsets, CanLab closes the loop with external physical references (GPS, OBD-II logs, video OCR) and advanced statistical correlation. This subsystem transforms raw CAN frame captures into confirmed physical signals with proven scales, offsets, and bit boundaries.

---

## Signal Analyzer & Classification Engine (`canlab/core/signal_analyzer.py`)
The signal analyzer inspects individual CAN IDs to profile byte behaviors, compute entropy, measure inter-frame timing variance, and classify message types. 

Key functions include:
- `compute_byte_entropy(series)` [canlab/core/signal_analyzer.py:62-69]() computes Shannon entropy ($-\sum p \log_2 p$) over byte value distributions (0–255).
- `analyze_id(frames, should_stop)` [canlab/core/signal_analyzer.py:72-111]() calculates frame frequency, inter-frame arrival time coefficient of variation (`iat_cv`), min/max/mean, change rates, and unique value counts per byte column (`B0`-`B7`).
- `_classify(stats, frames, should_stop)` [canlab/core/signal_analyzer.py:114-166]() identifies message categories: `DIAGNOSTIC`, `COUNTER`, `SENSOR`, `STATUS_FLAG`, `PACKED_BITFIELD`, `PERIODIC`, or `UNKNOWN`. Counters and checksum bytes are isolated first so they do not skew payload analysis.
- `analyze_all(df, should_stop)` [canlab/core/signal_analyzer.py:169-190]() iterates over unique CAN IDs in a dataset, generating a summary DataFrame of message classifications.

```mermaid
graph TD
    A["analyze_all"] --> B["analyze_id"]
    B --> C["compute_byte_entropy"]
    B --> D["_classify"]
    D --> E["_is_counter_byte"]
    D --> F["_checksum_byte_candidates"]
    D --> G["Payload Classification"]
    G --> H["SENSOR"]
    G --> I["STATUS_FLAG"]
    G --> J["PACKED_BITFIELD"]
    G --> K["PERIODIC"]

    sub5["Sources: canlab/core/signal_analyzer.py:62-190"]
    style sub5 fill:none,stroke:none
```
Sources: [canlab/core/signal_analyzer.py:62-190]()

---

## Cross-ID Correlation Engine (`canlab/core/correlation_engine.py`)
To discover relationships between distinct CAN IDs (e.g., matching a steering wheel angle broadcast on ID `0x123` to a motor feedback on ID `0x456`), the correlation engine aligns timestamps using nearest-neighbor indexing and computes Pearson $r$ across byte combinations.

Key routines:
- `_align(s1, t1, s2, t2, max_dt)` [canlab/core/correlation_engine.py:33-50]() vectorizes nearest-neighbor sample matching between timestamp arrays.
- `_best_r_with_lag(s1, t1, s2, t2, base_r)` [canlab/core/correlation_engine.py:53-78]() sweeps configurable lag offsets (`LAG_OFFSETS_MS = [-50, -25, -12, 0, 12, 25, 50]` [canlab/core/correlation_engine.py:14]()) to catch feed-forward or delayed transmission paths.
- `correlate_id_pair(frames_df, id1, id2, min_r, find_lag)` [canlab/core/correlation_engine.py:81-149]() evaluates byte-to-byte correlations between two specific IDs.
- `run_correlation_sweep(frames_df, min_r, max_id_pairs, find_lag, progress_cb)` [canlab/core/correlation_engine.py:152-179]() manages multi-pair sweeps across all unique CAN IDs, yielding sorted correlation dictionaries.

```mermaid
graph TD
    A["run_correlation_sweep"] --> B["correlate_id_pair"]
    B --> C["_align"]
    B --> D["pearsonr"]
    B --> E["_best_r_with_lag"]
    E --> C
    E --> D

    sub2["Sources: canlab/core/correlation_engine.py:33-179"]
    style sub2 fill:none,stroke:none
```
Sources: [canlab/core/correlation_engine.py:33-179]()

---

## Change-on-Action Detector (`canlab/core/change_detector.py`)
The `ChangeRecorder` class [canlab/core/change_detector.py:20-105]() tracks differential changes between a baseline state (e.g., vehicle stationary) and an action state (e.g., brake pedal pressed).

Key features:
- `capture_baseline(df)` and `capture_action(df)` [canlab/core/change_detector.py:25-29]() store windowed frame captures.
- `compute_delta()` [canlab/core/change_detector.py:35-105]() extracts per-ID, per-byte deltas, computes Mann-Whitney U test p-values (`_mannwhitney_p` [canlab/core/change_detector.py:133-140]()), persistence scores (`_persistence` [canlab/core/change_detector.py:143-146]()), change directions (`RISING`, `FALLING`, `TOGGLE`, `PULSE`, `SUSTAINED`) [canlab/core/change_detector.py:149-170](), and bit-level flips (`_changed_bits` [canlab/core/change_detector.py:173-176]()).

Sources: [canlab/core/change_detector.py:20-176]()

---

## Reference Series & External Data Ingestion (`canlab/core/reference_series.py`)
External data sources like GPS logs or OBD-II exports provide time-aligned physical reference values. The `ReferenceSeries` abstraction parses CSV columns and GPX tracks into uniform time-series arrays.

Key parsers handle ISO-8601 timestamps, convert latitudes and longitudes via Haversine distance calculations into speed profiles (`haversine_m`), and standardize units (`km/h`, `m/s`, `mph`, `deg`, `rad`) for downstream calibration engines.

Sources: [canlab/core/reference_series.py]()

---

## Reference Calibration & Refinement Engines (`canlab/core/reference_calibrate.py`, `canlab/core/calibrate_refine.py`)
Reference-free heuristics cannot prove what a byte means. `reference_calibrate.py` aligns a physical reference series against raw CAN bitfields, fitting scale and offset via least squares.

Key modules and methods:
- `_byte_matrix(frames_for_id)` [canlab/core/reference_calibrate.py:49-57]() extracts an $(N, 8)$ float matrix of byte values.
- `_extract_raw(mat, start_bit, length, big_endian)` [canlab/core/reference_calibrate.py:59-88]() performs vectorized little- and big-endian (Motorola) bit-field extraction.
- `_align_to_reference(frame_ts, raw, ref_ts, ref_val, max_dt)` [canlab/core/reference_calibrate.py:91-105]() matches capture timestamps to reference epochs.
- `_linfit_r2(raw, ref)` [canlab/core/reference_calibrate.py:108-119]() computes linear least-squares regressions returning scale, offset, and $R^2$.
- `calibrate_against_reference(...)` [canlab/core/reference_calibrate.py:121-149]() sweeps candidate bit widths (`_DEFAULT_WIDTHS = (8, 12, 16)` [canlab/core/reference_calibrate.py:46]()), accounting for time lags (`find_time_offset`) and deduplicating overlapping bit spans.
- Refinement filters in `canlab/core/calibrate_refine.py`:
  - `mask_sentinels(raw, length)` [canlab/core/calibrate_refine.py:69-96]() filters out-of-band "signal unavailable" sentinel codes (e.g., `0xFFFF`) using robust median absolute deviation (MAD) and structural anchor checks.
  - `snap_calibration(...)` [canlab/core/calibrate_refine.py:146-158]() rounds fitted scales to neat OEM values (`nice_scale` [canlab/core/calibrate_refine.py:26-40]()) if within a systematic bias budget.

```mermaid
graph TD
    A["calibrate_against_reference"] --> B["_byte_matrix"]
    A --> C["_extract_raw"]
    A --> D["_align_to_reference"]
    A --> E["_linfit_r2"]
    A --> F["mask_sentinels"]
    A --> G["snap_calibration"]
    G --> H["nice_scale"]

    sub3["Sources: canlab/core/reference_calibrate.py:49-149, canlab/core/calibrate_refine.py:26-158"]
    style sub3 fill:none,stroke:none
```
Sources: [canlab/core/reference_calibrate.py:49-149](), [canlab/core/calibrate_refine.py:26-158]()

---

## Calibrate Dialog & UI Integration (`canlab/ui/calibrate_dialog.py`)
The graphical interface for reference calibration is encapsulated in `CalibrateDialog` [canlab/ui/calibrate_dialog.py:33-145](). 

It offloads compute-heavy sweeps to a `ProgressWorker` [canlab/ui/compute_worker.py]() running off the GUI thread. Users can load reference files (`.csv`, `.gpx`), configure lag windows and minimum $R^2$ thresholds, review verification verdicts (`PASS` vs `UNCONFIRMED`), and commit verified signals directly into `AppState` DBC definitions as atomic undo/redo operations.

```mermaid
graph TD
    A["CalibrateDialog._run"] --> B["ProgressWorker"]
    B --> C["calibrate_many"]
    C --> D["calibrate_against_reference"]
    D --> E["Results Table Population"]
    E --> F["CalibrateDialog._add_selected"]
    F --> G["AppState.add_dbc_signals"]

    sub4["Sources: canlab/ui/calibrate_dialog.py:33-145, canlab/core/reference_calibrate.py:121-149"]
    style sub4 fill:none,stroke:none
```
Sources: [canlab/ui/calibrate_dialog.py:33-145](), [canlab/core/reference_calibrate.py:121-149]()

---

## Value Reversing & Decoding Utilities (`canlab/core/value_reverse.py`)
`value_reverse.py` provides supplementary helpers for extracting discrete enumerated value tables, bit-reversing raw values, and mapping non-linear bit patterns into interpretable state dictionaries.

Sources: [canlab/core/value_reverse.py]()

---

# Page: ML Intelligence & Anomaly Detection

# ML Intelligence & Anomaly Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/anomaly_detector.py](canlab/core/anomaly_detector.py)
- [canlab/core/live_watch.py](canlab/core/live_watch.py)
- [canlab/core/mcp_service.py](canlab/core/mcp_service.py)
- [canlab/tabs/intelligence_tab.py](canlab/tabs/intelligence_tab.py)
- [canlab/tabs/signal_intelligence_tab.py](canlab/tabs/signal_intelligence_tab.py)
- [docs/demo/record_stress.py](docs/demo/record_stress.py)
- [docs/demo/record_tigor.py](docs/demo/record_tigor.py)
- [docs/demo/record_tour.py](docs/demo/record_tour.py)
- [tests/test_canid.py](tests/test_canid.py)
- [tests/test_imports.py](tests/test_imports.py)
- [tests/test_live_watch.py](tests/test_live_watch.py)
- [tests/test_mcp_in_app.py](tests/test_mcp_in_app.py)
- [tests/test_ml_nan_safety.py](tests/test_ml_nan_safety.py)
- [tests/test_multiframe.py](tests/test_multiframe.py)
- [tests/test_nmea2000.py](tests/test_nmea2000.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



## Purpose and Scope
This document details the machine learning intelligence, anomaly detection, live bus watch monitoring, and signal classification architecture within CanLab. It covers the offline statistical analyzers, anomaly detection baselines (`ZScoreBaseline` and `IsolationForestBaseline`), the real-time event generator (`LiveWatch`), the 6-tab Signal Intelligence UI workspace, background `QThread` workers, and NaN safety mechanisms ensuring robust telemetry parsing.

Sources: `canlab/core/anomaly_detector.py:1-168]`, `canlab/core/live_watch.py:1-164]`, `canlab/tabs/signal_intelligence_tab.py:1-192]`

---

## 1. Signal Classifier & Automated Byte Role Analysis
The signal classifier assigns semantic roles to individual payload bytes across CAN message identifiers. Operating on message DataFrames, the analysis runs inside background threads to isolate heavy pandas grouping operations from the main GUI thread.

The classifier categorizes bytes into roles such as counters, checksums, booleans, physical values, or padding. Message-level classification (`classify_message_type`) evaluates DLC consistency, transmission frequency, and bit entropy patterns.

```mermaid
graph TD
    Data["DataFrameFrames"] --> Worker["ClassifyWorker"]
    Worker --> SF["classify_frame"]
    Worker --> SM["classify_message_type"]
    SF --> Roles["ByteRolesDict"]
    SM --> MsgType["MessageTypeDict"]
    Roles --> UI["SignalIntelligenceTab"]
    MsgType --> UI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space — Signal Classification Pipeline mapping user-facing actions to `ClassifyWorker`, `classify_frame`, and `classify_message_type`.*

Sources: `canlab/tabs/signal_intelligence_tab.py:34-52]`

---

## 2. Anomaly Detection Engine (`ZScoreBaseline` & `IsolationForestBaseline`)
CanLab implements two statistical anomaly detection backends located in `canlab/core/anomaly_detector.py`. 

### `ZScoreBaseline`
A pure-NumPy vectorised baseline scorer (`canlab/core/anomaly_detector.py:26-132]`). 
* **Fitting (`fit`)**: Groups frames by CAN ID, computes per-byte mean and standard deviation (`ddof=1`), and estimates message periodicity (median time delta `median_dt` and median absolute deviation `mad_dt`).
* **Scoring (`score_matrix`, `score`)**: Computes the root-mean-square (RMS) of standardized per-byte Z-scores across an $(N, 8)$ byte matrix, clipping values to a `[0.0, 1.0]` range based on a configurable sigma threshold (`threshold_sigma=4.0`).

```python
# Conceptual vectorised deviation scoring
z2 = np.where(use, ((mat - self._mean[can_id]) / self._std[can_id]) ** 2, 0.0)
rms = np.sqrt(np.where(count > 0, z2.sum(axis=1) / np.maximum(count, 1), 0.0))
score = np.clip(rms / self._sigma, 0.0, 1.0)
```

### `IsolationForestBaseline`
An optional scikit-learn backend (`canlab/core/anomaly_detector.py:135-168]`) that trains an `IsolationForest` estimator per CAN ID when sufficient training samples ($N \ge 20$) are available. It automatically falls back to `ZScoreBaseline` if `scikit-learn` is missing.

```mermaid
graph TD
    Raw["RawFramesDataFrame"] --> FitMethod["fit(frames_df)"]
    FitMethod --> ZScore["ZScoreBaseline._baselines"]
    FitMethod --> IForest["IsolationForestBaseline._models"]
    
    Live["LiveFrameBatch"] --> ScoreMatrix["score_matrix(can_id, mat)"]
    ZScore --> ScoreMatrix
    ScoreMatrix --> AnomalyScore["NormalizedAnomalyScore"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural Language Space to Code Entity Space — Anomaly Baseline fitting and scoring pipeline using `ZScoreBaseline` and `IsolationForestBaseline`.*

Sources: `canlab/core/anomaly_detector.py:26-168]`

---

## 3. Live Watch Monitoring & Event Streaming
While anomaly scoring is traditionally batch-oriented, `LiveWatch` (`canlab/core/live_watch.py:52-164]`) inspects incoming real-time frame batches against a pre-fitted baseline. It emits structured `WatchEvent` telemetry (`canlab/core/live_watch.py:36-50]`) categorized into four distinct types:

1. **`bytes`**: Payload values deviating significantly from baseline distribution (`score >= threshold`), throttled via a per-ID cooldown timer (`cooldown_s`).
2. **`new_id`**: Emergence of an arbitration ID not present in the training baseline.
3. **`burst`**: Transmission rate exceeding the fitted median periodicity by a set factor (`burst_factor`).
4. **`silent`**: Absence of expected periodic frames exceeding `min_silent_s`, re-armed automatically upon message return.

Time tracking relies exclusively on the **frame clock** (`Timestamp` field) rather than the wall clock, guaranteeing deterministic replay behavior.

```mermaid
graph TD
    Batch["observe(frames_df)"] --> Extract["ExtractTimestampsAndBytes"]
    Extract --> ScoreEval["EvaluateBaselineScores"]
    ScoreEval --> CheckBytes["Score >= Threshold?"]
    ScoreEval --> CheckNew["ID in Fitted Baseline?"]
    ScoreEval --> CheckSilence["Inter-frame Delta Exceeded?"]
    ScoreEval --> CheckBurst["Frame Rate Exceeded?"]
    
    CheckBytes --> E1["WatchEvent: bytes"]
    CheckNew --> E2["WatchEvent: new_id"]
    CheckSilence --> E3["WatchEvent: silent"]
    CheckBurst --> E4["WatchEvent: burst"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `canlab/core/live_watch.py:36-164]*`

---

## 4. Signal Intelligence UI & Worker Thread Architecture
The `SignalIntelligenceTab` (`canlab/tabs/signal_intelligence_tab.py:191-1281]`) provides 6 analytical sub-tabs driven by asynchronous `QThread` workers to maintain UI responsiveness:

* **Byte Roles**: `ClassifyWorker` runs `classify_frame` and `classify_message_type`.
* **Checksum RE**: `ChecksumWorker` executes brute-force checksum algorithm guesses via `canlab.core.checksum_guesser`.
* **Correlation**: `CorrelationWorker` runs cross-ID Pearson correlation sweeps via `run_correlation_sweep`.
* **Change Detector**: `ChangeWorker` detects payload delta occurrences around specified temporal timestamps.
* **Anomaly Detector**: `AnomalyFitWorker` and `AnomalyScoreWorker` manage baseline fitting and dataframe scoring.
* **Embeddings**: `EmbeddingWorker` indexes signal vector spaces via `signal_embedding.build_index`.

```mermaid
graph TD
    Tab["SignalIntelligenceTab"] --> WorkerPool["WorkerPool Manager"]
    WorkerPool --> CW["ClassifyWorker"]
    WorkerPool --> Chk["ChecksumWorker"]
    WorkerPool --> Cor["CorrelationWorker"]
    WorkerPool --> Anom["AnomalyFitWorker"]
    WorkerPool --> Emb["EmbeddingWorker"]
    
    CW --> SignalReady["result_ready Signal"]
    Chk --> SignalReady
    Cor --> SignalReady
    Anom --> SignalReady
    Emb --> SignalReady
    
    SignalReady --> MainUI["Update Table & Widgets"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Natural Language Space to Code Entity Space — Signal Intelligence Worker Architecture connecting `SignalIntelligenceTab` to `WorkerPool` and background threads.*

Sources: `canlab/tabs/signal_intelligence_tab.py:34-188]`, `tests/test_worker_lifecycle.py:40-127]`

---

## 5. NaN Safety & Numeric Robustness
CAN log files frequently contain truncated frames, variable payload lengths (DLC < 8), or uninitialized bytes. CanLab implements strict NaN safety across all ML, PGN scanning, and intelligence modules:

* **Payload Extraction**: `_frame_bytes` (`canlab/tabs/intelligence_tab.py:25-39]`) explicitly checks for `None` and IEEE 754 NaN values (`value != value`), preventing conversion crashes on short frames.
* **J1939 & NMEA 2000 Previews**: `_decoded_preview` (`canlab/tabs/intelligence_tab.py:42-73]`) safely unpacks diagnostic trouble codes (DTCs) and lamp statuses without raising errors on non-scalar payloads.
* **Matrix Conversion**: Vectorized NumPy routines handle missing bytes by imputing or masking via finite checks (`np.isfinite`), preventing propagation of NaN exceptions through Z-score matrix operations.

```python
# Example NaN safety guard in intelligence parsing
for i in range(8):
    value = row.get(f"B{i}", None)
    if value is None or value != value:  # NaN is not equal to itself
        break
    out.append(int(value) & 0xFF)
```

Sources: `canlab/tabs/intelligence_tab.py:25-73]`, `tests/test_ml_nan_safety.py:1-50]`, `tests/test_live_watch.py:97-102]`

---

# Page: AI Assistant Engine

# AI Assistant Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/adapters.py](canlab/core/adapters.py)
- [canlab/core/ai_client.py](canlab/core/ai_client.py)
- [canlab/core/ai_memory.py](canlab/core/ai_memory.py)
- [canlab/core/plugin_loader.py](canlab/core/plugin_loader.py)
- [canlab/settings_dialog.py](canlab/settings_dialog.py)
- [canlab/tabs/ai_engine_tab.py](canlab/tabs/ai_engine_tab.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_adapters.py](tests/test_adapters.py)
- [tests/test_ai_openai.py](tests/test_ai_openai.py)

</details>



## Purpose and Scope

The AI Assistant Engine provides offline and online large language model (LLM) integration tailored for CAN bus reverse engineering. It translates raw frame streams, statistical metrics, and machine learning heuristics into structured signal hypotheses, DBC entries, and byte mappings. This page details the multi-provider streaming architecture (`AIWorker`), prompt construction pipelines (`build_prompt`), persistent analysis memory (`ai_memory`), and the interactive workspace widget (`AIEngineTab`).

---

## 1. Multi-Provider Streaming Architecture (`AIWorker`)

The engine abstracts underlying LLM provider APIs into a unified PyQt thread (`AIWorker`), inheriting from `QThread`. It supports Anthropic, OpenAI, Groq, and local Ollama instances. Streaming responses are delivered asynchronously to the UI via Qt signals (`chunk_received`, `finished`, `error`), preventing main-thread blocking during token generation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Analysis Request"] --> UI["AIEngineTab"]
    end
    
    subgraph "Code Entity Space"
        UI --> Worker["canlab/core/ai_client.py:AIWorker"]
        Worker --> CheckProvider{Provider Type}
        CheckProvider -->|Anthropic| AnthropicClient["anthropic.Anthropic"]
        CheckProvider -->|OpenAI| OpenAIClient["openai.OpenAI"]
        CheckProvider -->|Groq/Ollama| RESTClient["requests / httpx Stream"]
    end

    AnthropicClient -->|stream.text_stream| Emits["chunk_received.emit()"]
    OpenAIClient -->|chat.completions.create| Emits
    RESTClient -->|JSON Stream Line| Emits
    Emits --> UIUpdate["canlab/tabs/ai_engine_tab.py"]
```
*Figure 1: Bridging natural language requests to provider SDK client invocations through `AIWorker`.*

`AIWorker` manages lifecycle interruption and error-to-UI message mappings for rate limits, authentication failures, and missing models [canlab/core/ai_client.py:86-190](). Provider clients are imported lazily within execution methods to ensure optional SDKs (such as `anthropic` or `openai`) are not mandatory for running base application features [canlab/core/ai_client.py:148-151]().

Sources: `canlab/core/ai_client.py`, `canlab/tabs/ai_engine_tab.py`, `canlab/settings_dialog.py`

---

## 2. Prompt Construction, Statistics & ML Pre-Analysis

Before invoking an LLM backend, raw telemetry data from the active `DataFrame` is compiled into a structured prompt using `build_prompt()` [canlab/core/ai_client.py:32-83](). The prompt builder computes bus frequencies, byte-level statistical measures (minimum, maximum, mean, and Shannon entropy), and formats recent frame histories as hexadecimal strings [canlab/core/ai_client.py:38-71]().

```mermaid
graph TD
    Frames["frames_df: pd.DataFrame"] --> Stats["Compute Byte Statistics & Entropy"]
    Frames --> Recent["Extract Tail 20 Frames"]
    ML["ml_insights: str"] --> PromptBuilder["canlab/core/ai_client.py:build_prompt()"]
    Stats --> PromptBuilder
    Recent --> PromptBuilder
    Memory["ai_memory context"] --> PromptBuilder
    PromptBuilder --> FinalPrompt["Structured Context String"]
```
*Figure 2: Data flow pipeline from raw frame buffers and ML analysis into the constructed LLM prompt.*

The prompt incorporates explicit sections including vehicle profile hints [canlab/core/ai_client.py:133-140](), offline ML pre-analysis insights [canlab/core/ai_client.py:73-78](), and prior analysis memory contexts. This enforces factual grounding, preventing the model from hallucinating baseline parameters.

Sources: `canlab/core/ai_client.py`, `canlab/tabs/ai_engine_tab.py`

---

## 3. AI Memory Persistence (`ai_memory.py`)

To retain contextual continuity across sessions and projects, the assistant engine stores analysis conclusions in a local JSON store located at `~/.canlab/memory.json` [canlab/core/ai_memory.py:1-9](). 

Key functions managing memory state include:
- `load_memory()`: Reads and parses persisted JSON memory entries into a list structure [canlab/core/ai_memory.py:12-18]().
- `save_memory()`: Serializes memory entries back to disk safely [canlab/core/ai_memory.py:21-27]().
- `add_entry()`: Upserts conclusions associated with specific CAN arbitration IDs, trimming text to 500 characters [canlab/core/ai_memory.py:29-38]().
- `get_memory_context()`: Formats recent memory entries into textual blocks for prompt injection [canlab/core/ai_memory.py:41-48]().
- `merge_entries()`: Combines project archives with session memory without duplicating identical conclusions [canlab/core/ai_memory.py:51-66]().

Sources: `canlab/core/ai_memory.py`, `canlab/tabs/ai_engine_tab.py`

---

## 4. The AI Engine Tab & Interactive UI (`AIEngineTab`)

The GUI integration is hosted in `canlab/tabs/ai_engine_tab.py` as `AIEngineTab` [canlab/tabs/ai_engine_tab.py:25-](). It divides the workspace into a left-side analysis queue and a right-side multi-tab analysis viewer.

```mermaid
graph TD
    subgraph "UI Component Space"
        Tab["canlab/tabs/ai_engine_tab.py:AIEngineTab"] --> Queue["queue_list: QListWidget"]
        Tab --> State["canlab/core/state.py:AppState"]
        Tab --> WorkerController["AIWorker Thread Manager"]
    end

    subgraph "Persistence & Client Space"
        WorkerController --> Client["canlab/core/ai_client.py:AIWorker"]
        Tab --> MemoryMgr["canlab/core/ai_memory.py"]
        MemoryMgr --> Disk[".canlab/memory.json"]
    end
```
*Figure 3: Component relationship between `AIEngineTab`, thread management, and memory storage.*

### Core UI Features
- **Queue Management**: Allows operators to queue single selected IDs [canlab/tabs/ai_engine_tab.py:111-113](), all unknown IDs [canlab/tabs/ai_engine_tab.py:115-117](), or the complete active ID set [canlab/tabs/ai_engine_tab.py:119-121]() for batch processing.
- **Provider Badging**: Dynamically updates active API provider indicators and styling based on configuration settings [canlab/tabs/ai_engine_tab.py:66-78]().
- **Interactive Chat & Natural Language Queries**: Provides dedicated input boxes for natural language prompts (`_nl_worker`) alongside structured signal analysis output views decorated with typewriter animations and cursor effects [canlab/tabs/ai_engine_tab.py:37-43]().

Sources: `canlab/tabs/ai_engine_tab.py`, `canlab/core/ai_client.py`, `canlab/core/ai_memory.py`

---

# Page: Protocols & Diagnostics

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

# Page: ISO-TP, UDS & Security Access

# ISO-TP, UDS & Security Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [canlab/core/isotp.py](canlab/core/isotp.py)
- [canlab/core/obd2_pids.py](canlab/core/obd2_pids.py)
- [canlab/core/obd2_poller.py](canlab/core/obd2_poller.py)
- [canlab/core/security_access.py](canlab/core/security_access.py)
- [canlab/core/test_sequence.py](canlab/core/test_sequence.py)
- [canlab/core/uds.py](canlab/core/uds.py)
- [canlab/tabs/diagnostics_tab.py](canlab/tabs/diagnostics_tab.py)
- [canlab/tabs/widgets/doip_panel.py](canlab/tabs/widgets/doip_panel.py)
- [canlab/tabs/widgets/xcp_panel.py](canlab/tabs/widgets/xcp_panel.py)
- [tests/test_interop.py](tests/test_interop.py)
- [tests/test_isotp.py](tests/test_isotp.py)
- [tests/test_obd2_pids.py](tests/test_obd2_pids.py)
- [tests/test_uds.py](tests/test_uds.py)
- [tests/test_uds_safety.py](tests/test_uds_safety.py)

</details>



## Purpose and Scope

This page documents the higher-layer diagnostic protocols implemented in CanLab, specifically focusing on ISO-15765-2 (ISO-TP) multi-frame segmentation, ISO-14229 (UDS) services and OBD-II (SAE J1979) scanning, ISO-14229 Security Access (Service `0x27`) seed-key computation, automated test sequences, and the `DiagnosticsTab` workflow with built-in safety interlocks [canlab/tabs/diagnostics_tab.py:1-55](), [canlab/core/isotp.py:1-20](), [canlab/core/uds.py:1-6](), [canlab/core/security_access.py:1-22](), [canlab/core/test_sequence.py:1-15]().

---

## 1. ISO-TP (ISO 15765-2) Implementation & Data Flow

CanLab implements a single-channel, blocking ISO-TP send/receive session engine via `ISOTPSession` [canlab/core/isotp.py:61-65](). The un-framed payload contract requires callers to pass service bytes only (e.g., `[0x22, 0xF1, 0x90]`) without PCI or length bytes, returning the response service bytes similarly [canlab/core/isotp.py:10-13]().

### Frame Types and Protocol Control Information (PCI)
* **Single Frame (SF)** (`N_PCI = 0x0x`): Used for payloads fitting within a single CAN frame [canlab/core/isotp.py:5-5](). For CAN FD, escape single frames use PCI `0x00` followed by a full length byte when `tx_dl > 8` [canlab/core/isotp.py:106-108]().
* **First Frame (FF)** (`N_PCI = 0x1x`): Initiates multi-frame transmission for payloads exceeding single-frame limits [canlab/core/isotp.py:6-6](), [canlab/core/isotp.py:118-120]().
* **Consecutive Frames (CF)** (`N_PCI = 0x2x`): Transmitted sequentially following Flow Control reception, honoring ECU-specified block sizes and separation times (`STmin`) [canlab/core/isotp.py:7-7](), [canlab/core/isotp.py:134-152]().
* **Flow Control (FC)** (`N_PCI = 0x3x`): Sent by the workstation or received from the ECU (`FC_CTS`, `FC_WAIT`, `FC_OVFLW`) [canlab/core/isotp.py:8-8](), [canlab/core/isotp.py:29-32]().

### Negative Response Code `0x78` (Response Pending) Handling
During long computations (such as security seed generation or flashing routines), ECUs respond with NRC `0x78` (`requestCorrectlyReceivedResponsePending`) [canlab/core/isotp.py:37-38](). `ISOTPSession` intercepts these frames using `is_response_pending()` and extends the timeout window up to `P2_STAR_DEFAULT` (5.0 seconds) across up to `MAX_PENDING` (20) iterations [canlab/core/isotp.py:37-39](), [canlab/core/isotp.py:45-48]().

```mermaid
graph TD
    "ISOTPSessionRequest"["ISOTPSession.send"] --> "PayloadCheck{"Payload Size"}"
    "PayloadCheck{"Payload Size"}" -->|">= 8 bytes"| "FF["First Frame + Data Chunk"]"
    "PayloadCheck{"Payload Size"}" -->|"< 8 bytes"| "SF["Single Frame / FD Escape"]"
    "FF" --> "gated_send["gated_send() via safety.py"]"
    "SF" --> "gated_send"
    "gated_send" --> "ECU["ECU Response"]"
    "ECU" --> "ReceiveMatch{"ISO-TP Frame Match"}"
    "ReceiveMatch{"ISO-TP Frame Match"}" -->|"NRC 0x78"| "Pending["is_response_pending() == True"]"
    "Pending" --> "WaitTimer["Wait P2* Timer / Max 20 Retries"]"
    "WaitTimer" --> "ECU"
    "ReceiveMatch{"ISO-TP Frame Match"}" -->|Complete Payload| "ReturnPayload["Return Assembled Payload Bytes"]"
```
*Sources: [canlab/core/isotp.py:61-172](), [canlab/core/uds.py:178-186]()*

---

## 2. UDS & OBD-II Core Services and Safety Filters

Diagnostic scanners and pollers execute service requests over `ISOTPSession` [canlab/core/uds.py:184-186](), [canlab/core/obd2_poller.py:32-36]().

### UDS Scanner & OBD-II Poller (`UDSScanner`, `OBD2Poller`)
* **`UDSScanner` (`QThread`)**: Executes diagnostic scans including PID discovery (`PID`), DTC reads (`DTC`), deep diagnostic scans (`DEEP`), and UDS service sweeps (`SERVICES`) [canlab/core/uds.py:130-174]().
* **`OBD2Poller` (`QThread`)**: Periodically polls SAE J1979 Mode 01 PIDs using physical addressing (`_TX_ID = 0x7E0`, `_RX_ID = 0x7E8`) [canlab/core/obd2_poller.py:1-36](). It decodes sensor values using published formulas defined in `PID_TABLE` [canlab/core/obd2_pids.py:1-173]().

### Safety Interlocks: `DESTRUCTIVE_SERVICES`
To prevent accidental ECU reboots, security lockouts, or memory overwrites during automated service discovery, `UDSScanner` maintains a dictionary of state-changing service IDs called `DESTRUCTIVE_SERVICES` [canlab/core/uds.py:46-63](). By default, the service scan skips these IDs unless `allow_unsafe=True` is explicitly passed [canlab/core/uds.py:150-154]():

```python
DESTRUCTIVE_SERVICES = {
    0x11: "ECUReset",
    0x14: "ClearDiagnosticInformation",
    0x27: "SecurityAccess (lockout risk)",
    0x28: "CommunicationControl",
    0x2E: "WriteDataByIdentifier",
    0x31: "RoutineControl",
    0x34: "RequestDownload",
    0x85: "ControlDTCSetting",
    # ...
}
```
*(See implementation in [canlab/core/uds.py:46-63]())*

```mermaid
graph TD
    subgraph "Code Entity Space"
        DT["DiagnosticsTab"] -->|spawns| US["UDSScanner"]
        DT -->|spawns| OP["OBD2Poller"]
        US -->|checks| DS["DESTRUCTIVE_SERVICES"]
        US -->|registers worker| SW["safety.register_tx_worker"]
        OP -->|registers worker| SW
        US -->|uses transport| IS["ISOTPSession"]
        OP -->|uses transport| IS
    end
```
*Sources: [canlab/core/uds.py:46-176](), [canlab/core/obd2_poller.py:12-39](), [canlab/tabs/diagnostics_tab.py:19-30]*

---

## 3. Security Access (UDS Service 0x27)

UDS Service `0x27` handles unlocking restricted ECU security levels via seed-key exchanges [canlab/core/security_access.py:1-22]().

### Execution Modes
1. **`AUTO`**: Iterates through built-in algorithms sequentially, falling back to a custom user script if provided [canlab/core/security_access.py:3-5]().
2. **`SCRIPT`**: Executes `compute_key(seed: bytes, level: int) -> bytes` loaded from an external Python file via `load_script_algorithm()` [canlab/core/security_access.py:6-6](), [canlab/core/security_access.py:78-86]().
3. **`BRUTEFORCE`**: Iterates through possible key combinations for 1-to-2 byte keys [canlab/core/security_access.py:7-9](). It monitors response negative return codes to detect ECU attempt lockouts (`NRC_EXCEEDED_ATTEMPTS = 0x36`, `NRC_TIME_DELAY_NOT_EXPIRED = 0x37`) and halts immediately [canlab/core/security_access.py:43-44]().

### Built-in Seed-Key Algorithms
`BUILTIN_ALGORITHMS` defines standard transformations evaluated during `AUTO` mode [canlab/core/security_access.py:66-75]():
* `identity`: `key = seed`
* `xor_ff`: `key = seed ^ 0xFF...FF`
* `not_seed`: `key = ~seed & mask`
* `add_const`: `key = (seed_int + 0xC541) & mask`
* `xor_secret`: `key = seed ^ 0xA1B2C3D4`
* `rotate_left3`: `key = rol(seed, 3)`
* `formula_h`: `key = ((seed_int + 0x9557) ^ 0xFEED) & mask` (common on Korean ECUs)
* `sub_const`: `key = (seed_int - 0x1234) & mask`

Session histories are persisted locally in `~/.canlab/security_sessions.json` [canlab/core/security_access.py:21-21](), [canlab/core/security_access.py:48-48]().

*Sources: [canlab/core/security_access.py:1-111]*

---

## 4. Test Sequences and Automated Diagnostics

Automated test sequences execute structured validation steps against CAN devices using `TestSequenceWorker` (`QThread`) [canlab/core/test_sequence.py:10-15](), [canlab/core/test_sequence.py:65-89]().

### Step Types (`StepType`)
* **`INJECT`**: Transmits a specific byte value onto a CAN ID using `gated_send()` [canlab/core/test_sequence.py:29-29](), [canlab/core/test_sequence.py:118-131]().
* **`WAIT`**: Pauses execution for a specified duration in milliseconds [canlab/core/test_sequence.py:30-30](), [canlab/core/test_sequence.py:112-116]().
* **`ASSERT`**: Samples incoming frames for a target CAN ID and verifies that a specific byte falls within `[assert_min, assert_max]` [canlab/core/test_sequence.py:31-31](), [canlab/core/test_sequence.py:135-146](). Fails and halts execution if constraints are violated [canlab/core/test_sequence.py:102-105]().
* **`RECORD`**: Captures signal values into the test result log without asserting pass/fail conditions [canlab/core/test_sequence.py:32-32](), [canlab/core/test_sequence.py:135-141]().

Before running, workers register with the global safety module via `safety.register_tx_worker(self)` to ensure transmit actions respect the global ARM TX lock [canlab/core/test_sequence.py:82-84]().

*Sources: [canlab/core/test_sequence.py:1-163]*

---

## 5. Diagnostics Tab Workflow

The `DiagnosticsTab` widget (`QWidget`) organizes higher-layer protocol operations into a multi-tab interface [canlab/tabs/diagnostics_tab.py:19-55]():

```mermaid
graph TD
    subgraph "Code Entity Space"
        DT["DiagnosticsTab"] --> TW["QTabWidget"]
        TW -->|"OBD-II / UDS"| OBT["_build_obd_tab()"]
        TW -->|"UDS DEEP SCAN"| DPT["_build_deep_tab()"]
        TW -->|"UDS SERVICES"| SVT["_build_svc_tab()"]
        TW -->|"SECURITY ACCESS"| SAT["_build_secacc_tab()"]
        TW -->|"BUS LOAD"| LDT["_build_load_tab()"]
        TW -->|"BUS HEALTH"| HLT["_build_health_tab()"]
        TW -->|"XCP"| XCP["XCPPanel"]
        TW -->|"DoIP"| DOI["DoIPPanel"]
    end
```

### Tab Workflows
* **OBD-II / UDS Tab**: Scans live PIDs, reads Diagnostic Trouble Codes (`ReadDTCByStatusMask` / service `0x19 02`), and clears DTCs (`ClearDTCInfo` / service `0x14`) [canlab/tabs/diagnostics_tab.py:72-78](). Diagnostic traffic is monitored via a passive background RX log poller [canlab/tabs/diagnostics_tab.py:31-36]().
* **Security Access Tab**: Configures ECU target addresses, diagnostic sessions (`Extended`, `Programming`, `Default`), access levels, and execution modes (`AUTO`, `SCRIPT`, `BRUTEFORCE`) [canlab/tabs/diagnostics_tab.py:125-157]().
* **Bus Load & Health Tabs**: Computes utilization metrics and health diagnostics from incoming frame frequencies.

*Sources: [canlab/tabs/diagnostics_tab.py:1-55](), [canlab/tabs/diagnostics_tab.py:70-157]*

---

# Page: OBD-II Support

# OBD-II Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [canlab/core/obd2_pids.py](canlab/core/obd2_pids.py)
- [canlab/core/obd2_poller.py](canlab/core/obd2_poller.py)
- [canlab/core/security_access.py](canlab/core/security_access.py)
- [canlab/core/test_sequence.py](canlab/core/test_sequence.py)
- [canlab/core/uds.py](canlab/core/uds.py)
- [canlab/tabs/diagnostics_tab.py](canlab/tabs/diagnostics_tab.py)
- [canlab/tabs/gateway_tab.py](canlab/tabs/gateway_tab.py)
- [canlab/tabs/obd_dashboard_tab.py](canlab/tabs/obd_dashboard_tab.py)
- [canlab/tabs/widgets/doip_panel.py](canlab/tabs/widgets/doip_panel.py)
- [canlab/tabs/widgets/xcp_panel.py](canlab/tabs/widgets/xcp_panel.py)
- [canlab/theme.py](canlab/theme.py)
- [canlab/ui/animations.py](canlab/ui/animations.py)
- [canlab/ui/tokens.py](canlab/ui/tokens.py)
- [tests/test_isotp.py](tests/test_isotp.py)
- [tests/test_obd2_pids.py](tests/test_obd2_pids.py)
- [tests/test_uds.py](tests/test_uds.py)

</details>



CanLab provides comprehensive support for SAE J1979 Mode 01 OBD-II diagnostics, enabling real-time parameter identification (PID) polling, multi-window PID discovery, Diagnostic Trouble Code (DTC) reading/clearing, and graphical telemetry visualization via specialized dashboard widgets and background worker threads.

---

## 1. Core OBD-II PID Tables & Decoding Logic

The foundational telemetry definitions and mathematical conversion formulas reside in `canlab/core/obd2_pids.py`. The module exposes `PID_TABLE`, a dictionary mapping integer PID identifiers to metadata attributes including human-readable names, measurement units, expected value ranges, and decoding lambdas operating on raw payload bytes (`A`, `B`, `C`, `D`).

```python
PID_TABLE: dict[int, dict] = {
    0x0C: {
        "name": "Engine RPM",
        "unit": "rpm",
        "min": 0, "max": 8000,
        "decode": lambda b: ((b[0] << 8) | b[1]) / 4,
    },
    ...
}
```

Key decoding functions and bitmask utilities provided in `canlab/core/obd2_pids.py`:
- `decode_pid(pid: int, data: bytes) -> Optional[float]`: Validates payload length against expected response sizes and evaluates the registered lambda expression.
- `supported_pids_from_mask(mask_data: bytes, base: int = 0x00) -> list[int]`: Interprets 4-byte bitmask responses from PID query bases (`0x00`, `0x20`, `0x40`, etc.) to determine active vehicle parameters, including continuation flag processing [tests/test_obd2_pids.py:4-28]().
- `decode_obd_dtcs(payload: bytes, mode: int = 0x03) -> Optional[list[str]]`: Parses standard diagnostic trouble codes across modes 03, 07, and 0A [tests/test_obd2_pids.py:31-77]().

Sources: `canlab/core/obd2_pids.py:1-174](), [tests/test_obd2_pids.py:1-77]()`

---

## 2. ISO-TP Physical Addressing & Poller Engine

Live polling of OBD-II PIDs is executed asynchronously via the `OBD2Poller` QThread subclass in `canlab/core/obd2_poller.py`. It communicates with vehicle Electronic Control Units (ECUs) using physical addressing (`_TX_ID = 0x7E0`, `_RX_ID = 0x7E8`) via `ISOTPSession` [canlab/core/obd2_poller.py:7-36]().

```
+-------------------------------------------------------------+
|                  OBD2Poller (QThread)                       |
|  - Manages polling interval timer                           |
|  - Registers with safety system (safety.register_tx_worker) |
+------------------------------+------------------------------+
                               | requests [0x01, pid]
                               v
+------------------------------+------------------------------+
|                ISOTPSession (canlab.core.isotp)             |
|  - Single/Multi-frame segmentation & PCI handling           |
|  - Waits out NRC 0x78 (Response Pending)                    |
+------------------------------+------------------------------+
                               | ISO-TP frame exchange
                               v
+------------------------------+------------------------------+
|            CAN Bus / RecordingBus (canlab.core)             |
+-------------------------------------------------------------+
```

### Poller Execution and Discovery Workflow
1. **Thread Initialization**: `OBD2Poller` initializes with target PIDs, poll interval (`interval_ms`), and execution mode (`discover_only`) [canlab/core/obd2_poller.py:17-25]().
2. **Safety Registration**: `run()` registers the worker with the global transmit interlock (`safety.register_tx_worker(self)`) before executing [canlab/core/obd2_poller.py:33-38]().
3. **PID Polling Loop**: Iterates through requested Pids, transmitting Mode 01 requests (`0x01 + pid`) and passing response payloads to `decode_pid()` [canlab/core/obd2_poller.py:45-59](). Valid measurements emit `pid_value(int, float, str)` [canlab/core/obd2_poller.py:13]().
4. **PID Discovery**: When `discover_only` is active, `_do_discover()` walks through bitmask windows (`0x00`, `0x20`, `0x40`, etc.), inspecting bit 32 to determine if higher-order continuation windows exist before emitting `pids_discovered(list)` [canlab/core/obd2_poller.py:61-86]().

Sources: `canlab/core/obd2_poller.py:1-87](), [tests/test_uds.py:84-100]()`

---

## 3. OBD Dashboard Tab & Live Gauges

User-facing telemetry visualization is handled by `OBDashboardTab` (`canlab/tabs/obd_dashboard_tab.py`), supplemented by the diagnostic scanner interface (`DiagnosticsTab` in `canlab/tabs/diagnostics_tab.py`).

### UI Layout & Components
- **Control Panel (`QScrollArea`)**: Contains bus status labels, poll rate configuration (`QSpinBox`), selectable PID list (`QListWidget`), auto-discovery triggers, and `START`/`STOP` polling buttons [canlab/tabs/obd_dashboard_tab.py:83-148]().
- **Gauge Grid (`QGridLayout`)**: Dynamically populates custom half-arc gauge widgets (`_GaugeWidget`) for each active PID [canlab/tabs/obd_dashboard_tab.py:150-154]().

| Widget Class | File Path | Role |
| :--- | :--- | :--- |
| `OBDashboardTab` | `canlab/tabs/obd_dashboard_tab.py:65` | Primary live dashboard tab container |
| `_GaugeWidget` | `canlab/tabs/obd_dashboard_tab.py:16` | Custom half-arc telemetry gauge rendered via `QPainter` |
| `DiagnosticsTab` | `canlab/tabs/diagnostics_tab.py:19` | UDS/OBD-II scanner tab with DTC reading and raw response logging |

`_GaugeWidget` renders scale arcs, current numerical values formatted in monospace fonts, units, and parameter names directly using `QPainter` overrides without external charting dependencies [canlab/tabs/obd_dashboard_tab.py:33-62]().

Sources: `canlab/tabs/obd_dashboard_tab.py:1-180](), [canlab/tabs/diagnostics_tab.py:1-109]()`

---

## 4. Architecture & Data Flow

### Diagram: OBD-II Telemetry Pipeline (Natural Language to Code Entity Space)
The following diagram connects high-level OBD concepts to their concrete Python symbols across `canlab/core` and `canlab/tabs`.

```mermaid
graph TD
    User["User UI Action"] -->|Click START| OBDTab["OBDashboardTab<br/>canlab/tabs/obd_dashboard_tab.py"]
    OBDTab -->|Spawns| Poller["OBD2Poller<br/>canlab/core/obd2_poller.py"]
    Poller -->|Registers TX| Safety["safety.py<br/>canlab/core/safety.py"]
    Poller -->|Requests PID| ISO["ISOTPSession<br/>canlab/core/isotp.py"]
    ISO -->|Physical Frame| Bus["Bus / RecordingBus"]
    Bus -->|Response Payload| ISO
    ISO -->|Decoded Payload| Poller
    Poller -->|Calls| Decoder["decode_pid()<br/>canlab/core/obd2_pids.py"]
    Decoder -->|Looks up| Table["PID_TABLE<br/>canlab/core/obd2_pids.py"]
    Poller -->|Emits pid_value| AppState["AppState / Signal Router<br/>canlab/core/state.py"]
    AppState -->|Updates| Gauge["_GaugeWidget<br/>canlab/tabs/obd_dashboard_tab.py"]
```
Sources: `canlab/core/obd2_pids.py:1-174](), [canlab/core/obd2_poller.py:12-86](), [canlab/tabs/obd_dashboard_tab.py:16-180]()`

### Diagram: Diagnostic Scanning & DTC Workflow
```mermaid
graph TD
    DiagTab["DiagnosticsTab<br/>canlab/tabs/diagnostics_tab.py"] -->|Clicks Scan/DTC| Scanner["UDSScanner<br/>canlab/core/uds.py"]
    Scanner -->|Mode: PID/DTC/SERVICES| ISO["ISOTPSession<br/>canlab/core/isotp.py"]
    ISO -->|Service Request| Bus["CAN Bus Interface"]
    Bus -->|Diagnostic Reply| ISO
    ISO -->|Payload Decoded| Scanner
    Scanner -->|Emits dtc_result| DiagTab
    DiagTab -->|Displays Codes| DTCBox["dtc_text / pid_table<br/>canlab/tabs/diagnostics_tab.py"]
```
Sources: `canlab/core/uds.py:130-176](), [canlab/tabs/diagnostics_tab.py:19-109]()`

---

# Page: J1939 & NMEA 2000

# J1939 & NMEA 2000

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/data/CANBOAT-NOTICE.txt](canlab/core/data/CANBOAT-NOTICE.txt)
- [canlab/core/data/n2k_pgns.json](canlab/core/data/n2k_pgns.json)
- [canlab/core/j1939.py](canlab/core/j1939.py)
- [canlab/core/j1939_db.py](canlab/core/j1939_db.py)
- [canlab/core/multiframe.py](canlab/core/multiframe.py)
- [canlab/core/n2k_db.py](canlab/core/n2k_db.py)
- [tests/real_data/acceptance_stress.py](tests/real_data/acceptance_stress.py)
- [tests/test_j1939_spns.py](tests/test_j1939_spns.py)
- [tests/test_n2k_db.py](tests/test_n2k_db.py)
- [tools/build_n2k_table.py](tools/build_n2k_table.py)

</details>



## Purpose and Scope
This page covers CanLab’s protocol support for 29-bit extended CAN identifier standards: **SAE J1939** (heavy-duty commercial vehicles) and **NMEA 2000** (marine electronics). Both protocols share the same 29-bit CAN frame identifier layout and decomposition rules but diverge on data pages, parameter definitions, and multi-frame transport protocols. 

CanLab provides offline heuristics, identifier decomposition, high-level parameter database lookups (`canlab/core/j1939_db.py` and `canlab/core/n2k_db.py`), a distillated Canboat table toolchain, and a robust multi-frame reassembly engine (`canlab/core/multiframe.py`) capable of parsing Broadcast Announce Messages (BAM), RTS/CTS point-to-point sessions, and NMEA 2000 fast packets.

---

## 1. 29-bit Identifier Parsing & Protocol Routing

SAE J1939 and NMEA 2000 messages occupy 29-bit extended CAN identifiers. The identifier is bit-sliced into priority, data page, PDU (Protocol Data Unit) format, PDU specific (or destination address), and source address.

```mermaid
graph TD
    Frame[Incoming 29-bit CAN Frame] --> IsExtended{is_j1939}
    IsExtended -- "arb_id > 0x7FF" --> ParseID[parse_j1939_id]
    ParseID --> ExtractBits["Extract Priority, DP, PF, PS, SA"]
    ExtractBits --> CheckPDU{"pf >= 0xF0 (PDU2)"}
    CheckPDU -- Yes --> PDU2["PGN = (DP<<16) | (PF<<8) | PS\nDA = 0xFF (Broadcast)"]
    CheckPDU -- No --> PDU1["PGN = (DP<<16) | (PF<<8)\nDA = PS (Destination)"]
    PDU2 --> CheckProto{is_nmea2000}
    PDU1 --> CheckProto
    CheckProto -- Yes --> N2KRoute["Route to NMEA 2000 Tables"]
    CheckProto -- No --> J1939Route["Route to J1939 Tables"]
```
*Sources: [canlab/core/j1939.py:39-97](), [canlab/core/multiframe.py:113-126]()*

### Implementation Details
* **`is_j1939(arb_id, is_extended)`**: Validates whether an arbitration ID utilizes the 29-bit extended format (`canlab/core/j1939.py:39-41]`).
* **`parse_j1939_id(arb_id)`**: Decomposes the 29-bit integer into its components:
  * Bits 26–28: Priority (`0`–`7`)
  * Bit 24: Data Page (`0` or `1`)
  * Bits 16–23: PGN high byte / PDU Format (`pf`)
  * Bits 8–15: PGN low byte / PDU Specific (`ps`)
  * Bits 0–7: Source Address (`sa`)
* **PDU1 vs. PDU2 Routing**: If `pf >= 0xF0`, it is a PDU2 broadcast message where `ps` forms part of the PGN group extension. If `pf < 0xF0`, it is a PDU1 addressed message where `ps` dictates the Destination Address (`da`) [canlab/core/j1939.py:64-69]().

---

## 2. Parameter Groups, SPNs & Diagnostic Messages

J1939 parameter definitions follow the **SAE J1939-71** specification. CanLab maps Parameter Group Numbers (PGNs) to structured collections of Suspect Parameter Numbers (SPNs) in `canlab/core/j1939_db.py`.

```mermaid
graph TD
    PGNDict[PGNS Database Mapping] --> LookupPGN["PGN Lookup (e.g. 0xF004 EEC1)"]
    LookupPGN --> SpnTuple["Tuple of Spn NamedTuples"]
    SpnTuple --> BitExtract["Bit & Byte Extraction (Spn.bit, Spn.bits)"]
    BitExtract --> ScaleOffset["Apply Scale & Offset (val * scale + offset)"]
    ScaleOffset --> RangeCheck["Validate Error / Not-Available Codes (0xFE, 0xFF)"]
    RangeCheck --> DecodedDict["Return Decoded {ParameterName: (Value, Unit)}"]
```
*Sources: [canlab/core/j1939_db.py:26-44](), [tests/test_j1939_spns.py:29-142]()*

### Key Classes & Functions
* **`Spn`**: A `NamedTuple` defining individual parameter coordinates: bit offset, bit length, scale factor, offset, unit, discrete state maps, and special value codes [canlab/core/j1939_db.py:26-39]().
* **`Pgn`**: Groups acronyms, descriptive titles, and a tuple of contained `Spn` definitions [canlab/core/j1939_db.py:41-49]().
* **Helper Builders**: `_v()` for whole-byte measured values, `_s()` for multi-bit discrete switch states (handling standard 2-bit error/not-available codes), and `_a()` for ASCII strings [canlab/core/j1939_db.py:53-65]().

---

## 3. Canboat-Derived NMEA 2000 Table & Decoding

Marine NMEA 2000 messages operate in the upper PGN range (including data page 1 items) and utilize specialized physical units (e.g., Kelvin for temperatures, radians for angles). 

CanLab bridges hand-written decoders with a comprehensive table derived from the **Canboat** project (`canlab/core/data/n2k_pgns.json`) [canlab/core/n2k_db.py:1-17]().

```mermaid
graph TD
    CanboatJSON[canboat.json Source Data] --> BuildScript[tools/build_n2k_table.py]
    BuildScript --> Filter["Prune Proprietary & Variable-Length Fields"]
    Filter --> OutputJSON[canlab/core/data/n2k_pgns.json]
    OutputJSON --> N2KDbModule[canlab/core/n2k_db.py]
    N2KDbModule --> DecodeFn["n2k_db.decode(pgn, data)"]
    DecodeFn --> UnitConv["Convert Kelvin to °C & Validate Ranges"]
    UnitConv --> ResultDict["Return Canonical N2K Dictionary"]
```
*Sources: [canlab/core/n2k_db.py:25-133](), [tools/build_n2k_table.py:39-89]()*

### Table Characteristics & Range Safety
* **Range Validation**: The table stores minimum and maximum valid ranges. Special NMEA 2000 bit patterns (such as all ones or error markers) are explicitly filtered out so that corrupt or unpopulated slots are never presented as valid physical readings [canlab/core/n2k_db.py:97-123]().
* **Temperature Normalization**: Temperatures received in Kelvin are automatically converted to degrees Celsius during decoding to align with commercial vehicle logs [canlab/core/n2k_db.py:130-131]().

---

## 4. Multi-Frame Reassembly Engine

Because standard CAN frames are limited to 8 payload bytes, larger messages must be fragmented across multiple frames. CanLab implements a stateful observer in `canlab/core/multiframe.py` that reconstructs multi-frame payloads without transmitting control frames (CTS/ACK), maintaining passive observation safety.

```mermaid
graph TD
    RawFrame[Incoming Transport Frame] --> CheckID{is_transport_id}
    CheckID -- TP.CM / TP.DT --> J1939TP[J1939-21 Reassembler Session]
    CheckID -- Fast Packet --> N2KFP[NMEA 2000 Fast Packet Session]
    J1939TP --> SessionState["Accumulate in _TpSession buffer"]
    N2KFP --> FpState["Accumulate in _FpSession buffer"]
    SessionState --> CompleteCheck{"All packets received?"}
    FpState --> CompleteCheck
    CompleteCheck -- Yes --> EmitsMsg[Yield Complete Message Object]
    CompleteCheck -- Timeout/Abort --> DropMsg[Mark Incomplete / Reason]
```
*Sources: [canlab/core/multiframe.py:48-186]()*

### Transport Protocols Supported
* **J1939-21 Transport Protocol (`TP.CM` / `TP.DT`)**: Handles connection management (PGN `0xEC00`) and data transfer (PGN `0xEB00`). Supports both Broadcast Announce Messages (BAM) and point-to-point RTS/CTS sessions keyed by sender, destination, and PGN [canlab/core/multiframe.py:11-21]().
* **NMEA 2000 Fast Packet**: Utilizes the first byte's top 3 bits as a sequence identifier and low 5 bits as a frame counter, with the second byte indicating total payload length up to 223 bytes [canlab/core/multiframe.py:17-21]().

---

## 5. Table Build Tooling & Acceptance Testing

To keep NMEA 2000 definitions synchronized with upstream marine standards, CanLab provides a build script that processes upstream JSON definitions [tools/build_n2k_table.py:1-17]().

### Build Tooling
* **`tools/build_n2k_table.py`**: Downloads or reads local Canboat JSON specifications, strips proprietary PGNs (which require manufacturer code context), removes variable-length trailing fields, and outputs a compact lookup table alongside its Apache 2.0 license notice [tools/build_n2k_table.py:34-124]().

### Acceptance Suites
* **`tests/real_data/acceptance_stress.py`**: Runs end-to-end performance and correctness checks across large corpora (such as 145,000+ frame J1939 truck recordings), verifying decode fidelity against real-world sensor values (e.g., engine speed, barometric pressure) [tests/real_data/acceptance_stress.py:2-17]().
* **`tests/test_j1939_spns.py`**: Pins individual byte offsets and bit-masks against verbatim frames captured from commercial trucks [tests/test_j1939_spns.py:1-13]().

---
Sources:
* [canlab/core/j1939.py:1-182]()
* [canlab/core/j1939_db.py:1-149]()
* [canlab/core/multiframe.py:1-186]()
* [canlab/core/n2k_db.py:1-133]()
* [tools/build_n2k_table.py:1-128]()
* [tests/real_data/acceptance_stress.py:1-182]()
* [tests/test_j1939_spns.py:1-142]()
* [tests/test_n2k_db.py:1-123]()

---

# Page: XCP & DoIP

# XCP & DoIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/doip.py](canlab/core/doip.py)
- [canlab/core/obd2_poller.py](canlab/core/obd2_poller.py)
- [canlab/core/opendbc_matcher.py](canlab/core/opendbc_matcher.py)
- [canlab/core/security_access.py](canlab/core/security_access.py)
- [canlab/core/test_sequence.py](canlab/core/test_sequence.py)
- [canlab/core/xcp.py](canlab/core/xcp.py)
- [canlab/tabs/widgets/doip_panel.py](canlab/tabs/widgets/doip_panel.py)
- [canlab/tabs/widgets/xcp_panel.py](canlab/tabs/widgets/xcp_panel.py)
- [tests/test_doip.py](tests/test_doip.py)
- [tests/test_isotp.py](tests/test_isotp.py)
- [tests/test_log_importers.py](tests/test_log_importers.py)
- [tests/test_opendbc_matcher.py](tests/test_opendbc_matcher.py)
- [tests/test_xcp.py](tests/test_xcp.py)

</details>



## Purpose and Scope
This section details the implementation of higher-layer automotive protocols in CanLab: **XCP** (Universal Measurement and Calibration Protocol, ASAM MCD-1) over CAN and **DoIP** (Diagnostics over IP, ISO 13400-2) over Ethernet. It covers the core transport mechanisms, wire formats, client APIs (`canlab/core/xcp.py`, `canlab/core/doip.py`), and their integration into the graphical user interface via background worker threads (`canlab/tabs/widgets/doip_panel.py`).

---

## 1. XCP Calibration Protocol & Client (`canlab/core/xcp.py`)

CanLab implements a read-only subset of the XCP-over-CAN protocol [canlab/core/xcp.py:1-9] designed for ECU measurement and internal variable inspection without altering flash memory or calibration parameters.

### Architecture & Read-Only Scope
Because the client restricts itself to reading ECU memory (`CONNECT`, `DISCONNECT`, `GET_STATUS`, `SET_MTA`, `UPLOAD`, `SHORT_UPLOAD`) [canlab/core/xcp.py:42-54], it does not execute memory-write or programming commands (`DOWNLOAD`, `PROGRAM`, `MODIFY_BITS`) [canlab/core/xcp.py:5-9]. This eliminates the risk of inadvertent ECU modification during diagnostic sessions. 

The transport relies on two message channels over CAN:
* **CRO (Command Request Object)**: Tester-to-slave command frames sent on `cro_id` [canlab/core/xcp.py:12-12].
* **DTO (Data Transfer Object)**: Slave-to-tester response and data frames received on `dto_id` [canlab/core/xcp.py:13-13].

### Key Classes and Functions
* `XCPClient`: The core blocking client handling connection negotiation, byte-order determination (Intel/Little-Endian vs. Motorola/Big-Endian), and memory block uploads [canlab/core/xcp.py:129-166].
* `XCPError`: Exception raised when the slave returns an error packet (`PID_ERR = 0xFE`) or a command times out, decoding error mnemonics from `XCP_ERROR_CODES` [canlab/core/xcp.py:82-118].

```python
# Typical XCP measurement usage pattern
cli = XCPClient(bus, cro_id=0x7E0, dto_id=0x7E8)
cli.connect()
raw_bytes = cli.read_memory(0x40000000, 4)
measured_val = cli.poll_measurement(0x40000000, 4)
cli.disconnect()
```
*[canlab/core/xcp.py:143-149]() *

### Diagram: XCP Client & Bus Interaction
```mermaid
graph TD
    A["XCPClient"] -->|"gated_send(cro_id)"| B["can.Bus"]
    B -->|"CRO Frame (CONNECT/SHORT_UPLOAD)"| C["ECU Slave"]
    C -->|"DTO Frame (RES/ERR)"| B
    B -->|"recv(timeout)"| A
    A -->|"XCPError / Parsed Data"| D["UI / Poller Worker"]

    sub-graph Core Logic
        A
        B
    end
```
**Sources:** `canlab/core/xcp.py:129-179`, `tests/test_xcp.py:93-110`

---

## 2. DoIP Transport & Client (`canlab/core/doip.py`)

**DoIP** (Diagnostics over IP, ISO 13400-2) wraps standard UDS diagnostic payloads within TCP/UDP frames, allowing high-speed communication over Ethernet instead of traditional physical CAN busses [canlab/core/doip.py:1-6].

### Wire Format & Header Structure
Every DoIP message utilizes a fixed 8-byte header followed by an optional payload [canlab/core/doip.py:8-14]:

| Offset | Field | Size | Description |
| :--- | :--- | :--- | :--- |
| 0 | Protocol Version | 1 byte | ISO 13400-2 version (`0x02`) [canlab/core/doip.py:42-42] |
| 1 | Inverse Version | 1 byte | Logical inverse (`0xFD` for `0x02`) [canlab/core/doip.py:43-43] |
| 2-3 | Payload Type | 2 bytes (BE) | Identifies message category (e.g., `0x0001`, `0x8001`) [canlab/core/doip.py:48-60] |
| 4-7 | Payload Length | 4 bytes (BE) | Length of subsequent payload data [canlab/core/doip.py:10-10] |

### Pure Encode/Decode Functions
`canlab/core/doip.py` provides pure helper functions for packet serialization and deserialization, enabling complete test coverage without requiring active network interfaces [canlab/core/doip.py:27-28]:
* `encode_header(payload_type, payload)` / `decode_header(data)` [canlab/core/doip.py:103-131]
* `encode_vehicle_id_request()` / `decode_vehicle_id_response(payload)` [canlab/core/doip.py:134-164]
* `encode_routing_activation_request(...)` / `decode_routing_activation_response(payload)` [canlab/core/doip.py:166-187]

### Diagram: DoIP Session & Socket Flow
```mermaid
graph TD
    A["DoIPPanel"] -->|"discover(timeout)"| B["socket (UDP Broadcast)"]
    B -->|"Vehicle Identification Request"| C["Vehicle ECU"]
    C -->|"Vehicle Announcement"| B
    B -->|"Entity List"| A
    A -->|"DoIPClient.connect()"| D["socket (TCP 13400)"]
    D -->|"Routing Activation Request"| C
    C -->|"Routing Activation Response"| D
    D -->|"client.request(UDS Payload)"| C
```
**Sources:** `canlab/core/doip.py:1-187`, `tests/test_doip.py:32-170`

---

## 3. UI Panels & Worker Integration (`canlab/tabs/widgets/doip_panel.py`)

Diagnostic sessions and protocol exchanges run off the main GUI thread using `QThread` workers to maintain responsiveness during network I/O or blocking socket timeouts [canlab/tabs/widgets/doip_panel.py:21-40].

### `DoIPPanel` Implementation
The DoIP user interface panel (`DoIPPanel`) is structured into distinct functional groups [canlab/tabs/widgets/doip_panel.py:42-112]:
1. **Discovery Group**: Triggers UDP broadcast entity discovery via `_DoIPWorker` [canlab/tabs/widgets/doip_panel.py:58-65]. Discovered entities (VIN, Logical Address, EID, IP) populate `entity_table` [canlab/tabs/widgets/doip_panel.py:67-77].
2. **Target Configuration**: Allows manual specification of target IP host, TCP port, and hexadecimal logical address [canlab/tabs/widgets/doip_panel.py:79-95].
3. **UDS Request Interface**: Submits raw hexadecimal UDS requests (e.g., `22 F1 90`) wrapped in DoIP diagnostic message frames [canlab/tabs/widgets/doip_panel.py:97-106].
4. **Log Output**: Displays transaction logs and error states [canlab/tabs/widgets/doip_panel.py:108-111].

```python
class _DoIPWorker(QThread):
    """Runs one blocking DoIP exchange off the GUI thread."""
    done = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn, parent=None):
        super().__init__(parent)
        self._fn = fn

    def run(self):
        try:
            self.done.emit(self._fn())
        except Exception as e:
            self.failed.emit(str(e))
```
*[canlab/tabs/widgets/doip_panel.py:21-34]()*

**Sources:** `canlab/tabs/widgets/doip_panel.py:1-178`

---

# Page: DBC Database & Exports

# DBC Database & Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/dbc_manager.py](canlab/core/dbc_manager.py)
- [canlab/core/lua_exporter.py](canlab/core/lua_exporter.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [canlab/tabs/plot_tab.py](canlab/tabs/plot_tab.py)
- [canlab/tabs/timeline_tab.py](canlab/tabs/timeline_tab.py)

</details>



This page provides a high-level overview of signal database management, bit-level coordinate mapping, and output generation within CanLab. The signal database subsystem bridges raw CAN frame payloads to semantic, engineering-unit signals using database definitions (primarily `.dbc` format via `cantools`). 

For deep technical details, see the child pages:
- [DBC Manager, Bit Coordinates & Builder Tab](#6.1)
- [Export & Interchange Formats](#6.2)

---

## 1. DBC Database Architecture & cantools Integration

CanLab manages signal decoding and encoding via a centralized database wrapper [canlab/core/dbc_manager.py:1-15](). All encode and decode operations pass through canonical signal dictionaries normalized by `norm_signal` and compiled into runtime databases via `signals_to_dbc_string` and `cantools.database.load_string` [canlab/core/dbc_manager.py:4-7](). 

This design guarantees that any signals defined or modified within the application can be serialized back to disk without format degradation or version incompatibilities in the underlying libraries.

### Diagram: DBC Pipeline Architecture
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Raw Signal Definitions"]
        B["Decoded Engineering Values"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["norm_signal() in dbc_manager.py"]
        D["signals_to_dbc_string()"]
        E["cantools.database.load_string()"]
        F["decode_frame() / encode_frame()"]
    end

    A --> C
    C --> D
    D --> E
    E --> F
    F --> B

    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```

Sources: [canlab/core/dbc_manager.py:1-74]()

---

## 2. DBC Builder Tab & Bit-Level Authoring

The graphical interface for signal management is centralized in `DBCBuilderTab` [canlab/tabs/dbc_builder_tab.py:23-28](). It provides a split-view workspace containing a searchable signal list, a signal metadata editor grid, and interactive undo/redo capabilities [canlab/tabs/dbc_builder_tab.py:36-171]().

Users can author new signals, adjust bit coordinates (supporting both little-endian LSB and Motorola/big-endian sawtooth conventions), define value tables/enums, and trigger automated drafting or cross-referencing against open-source repositories like `commaai/opendbc` [canlab/tabs/dbc_builder_tab.py:84-96]().

### Diagram: Builder UI & State Flow
```mermaid
graph LR
    subgraph CodeEntitySpace["Code Entity Space"]
        UI["DBCBuilderTab"]
        State["get_state() / dbc_updated"]
        Mgr["dbc_manager.py"]
    end

    UI -->|"Edits / Undo / Redo"| State
    State -->|"Emits Signal"| Mgr
    Mgr -->|"Refreshes List"| UI

    style UI fill:#none,stroke:#333,stroke-width:2px
    style State fill:#none,stroke:#333,stroke-width:2px
    style Mgr fill:#none,stroke:#333,stroke-width:2px
```

Sources: [canlab/tabs/dbc_builder_tab.py:23-125](), [canlab/core/dbc_manager.py:1-15]()

---

## 3. Export & Interchange Formats

Beyond native DBC files, CanLab supports importing and exporting a wide variety of industry-standard interchange formats and target-specific script generators [canlab/tabs/dbc_builder_tab.py:94-123](). 

Key supported exporters include:
- **Wireshark Lua Dissectors**: Generated via `signals_to_lua_dissector()` to parse custom CAN payloads and extract signals using performant, load-time field registrations compatible with Lua 5.1 through 5.4 [canlab/core/lua_exporter.py:1-85]().
- **AUTOSAR ARXML**: Import and export of AUTOSAR 4.x system templates.
- **Vector CANdb++**: Export with extended `BA_` attribute blocks.
- **openpilot DBC**: Strict formatting tailored for comma.ai tooling.

Sources: [canlab/tabs/dbc_builder_tab.py:94-123](), [canlab/core/lua_exporter.py:1-85]()

---

## Child Pages

- [DBC Manager, Bit Coordinates & Builder Tab](#6.1)
- [Export & Interchange Formats](#6.2)

---

# Page: DBC Manager, Bit Coordinates & Builder Tab

# DBC Manager, Bit Coordinates & Builder Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/auto_dbc.py](canlab/core/auto_dbc.py)
- [canlab/core/bit_coords.py](canlab/core/bit_coords.py)
- [canlab/core/checksums.py](canlab/core/checksums.py)
- [canlab/core/mux_detector.py](canlab/core/mux_detector.py)
- [canlab/core/signal_classifier.py](canlab/core/signal_classifier.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [canlab/ui/opendbc_dialog.py](canlab/ui/opendbc_dialog.py)
- [tests/test_checksums.py](tests/test_checksums.py)
- [tests/test_dbc_manager.py](tests/test_dbc_manager.py)
- [tests/test_j1939_dm1.py](tests/test_j1939_dm1.py)
- [tests/test_mux.py](tests/test_mux.py)

</details>



This page details the implementation of signal database management in CanLab, focusing on `cantools`-backed decoding, bit coordinate transformations between UI grid layouts and DBC specifications, the `DBCBuilderTab` UI workflow with undo/redo history, automated DBC draft generation from statistical heuristics, and Bus-to-OpenDBC matching integrations.

---

### 1. DBC Database Management & `cantools` Integration

CanLab manages signal databases primarily through wrapper functions around the third-party `cantools` library. The manager handles loading DBC files, extracting databases via `get_db()`, decoding live or recorded frames using `decode_frame()`, validating signal attributes via `validate_signals()`, and serializing signal dictionaries into valid DBC syntax using `signals_to_dbc_string()`.

- **Database Lifecycle**: Loaded databases reside within application state, feeding decoders across capture, explore, and analysis tabs.
- **Serialization & Conversion**: Signal schemas defined in memory are exported to text formats using `signals_to_dbc_string()`.

Sources: `[canlab/tabs/dbc_builder_tab.py:14-17]()`, `[tests/test_mux.py:45-62]()`

---

### 2. Bit Coordinate Conventions & Grid Transformation

Reverse engineering raw CAN frames requires translating between visual grid cells (byte rows with bit indices 7 down to 0) and standard DBC bit numbering conventions (little-endian LSB-first vs big-endian Motorola MSB-first).

The module `canlab/core/bit_coords.py` implements these coordinate transformations:
- **`cell(g: int)`**: Maps a linear grid index `g` (where `g = b*8 + col`) to a DBC bit coordinate, and is its own inverse [canlab/core/bit_coords.py:16-19]().
- **`grid_to_dbc(selected, little_endian)`**: Computes the `start_bit` and `length` for a set of selected grid cells [canlab/core/bit_coords.py:21-31](). For little-endian signals, the start bit is the minimum cell value (LSB). For big-endian signals, the top-left cell acts as the MSB.
- **`dbc_to_grid(start_bit, length, little_endian)`**: Returns the ordered list of grid cells covered by a DBC signal [canlab/core/bit_coords.py:34-50]().

```mermaid
graph TD
    UI_Grid["User_Clicks_Grid_Cells"] -->|grid_to_dbc| Bit_Coords["DBC_Start_Bit_And_Length"]
    Bit_Coords -->|Little-Endian_/_Motorola| DBC_Spec["cantools_Signal_Definition"]
    DBC_Spec -->|dbc_to_grid| UI_Grid
    
    subgraph "Code Entities"
        UI_Grid --> A["canlab/core/bit_coords.py:grid_to_dbc"]
        Bit_Coords --> B["canlab/core/bit_coords.py:cell"]
        DBC_Spec --> C["canlab/core/bit_coords.py:dbc_to_grid"]
    end
```
*Figure 1: Mapping Natural Language / Visual Bit Selection to `canlab/core/bit_coords.py` Functions.*

Sources: `[canlab/core/bit_coords.py:1-50]()`

---

### 3. DBC Builder Tab, Signal Editor & History

The `DBCBuilderTab` class (`canlab/tabs/dbc_builder_tab.py`) provides a split-pane interface containing a signal list view, toolbar action buttons (New, Import, Export, Undo, Redo, Validate, Auto-Build, Cross-Ref, Export OpenDBC, Export Lua, Import CAN Matrix, Import/Export ARXML, Export CANdb++), and a detailed signal property editor grid [canlab/tabs/dbc_builder_tab.py:23-124]().

- **Undo/Redo Stack**: Signal modifications support discrete undo (`_undo`) and redo (`_redo`) actions bound to keyboard shortcuts [canlab/tabs/dbc_builder_tab.py:58-65]().
- **Bit Grid Preview**: Visual byte-by-byte interactive matrix displaying bit coverage, supporting direct drag-selection and coordinate binding.

```mermaid
graph TD
    UserAction["User_Modifies_Signal_Properties"] --> HistoryStack["DBCBuilderTab_Undo_Redo_Stack"]
    HistoryStack --> StateUpdate["State_Signal_List_Updated"]
    StateUpdate --> DBCManager["canlab/core/dbc_manager.py"]
    DBCManager --> SignalString["signals_to_dbc_string"]

    subgraph "UI & Core Code Entities"
        UserAction --> TB["canlab/tabs/dbc_builder_tab.py:DBCBuilderTab"]
        HistoryStack --> U["canlab/tabs/dbc_builder_tab.py:_undo / _redo"]
        DBCManager --> DM["canlab/core/dbc_manager.py"]
    end
```
*Figure 2: Data flow for signal modifications and history tracking in the DBC Builder.*

Sources: `[canlab/tabs/dbc_builder_tab.py:23-124]()`, `[canlab/core/dbc_manager.py:1-17]()`

---

### 4. Automated DBC Drafting (`auto_dbc`)

CanLab drafts initial signal definitions from captured log statistics without guessing OEM semantic names [canlab/core/auto_dbc.py:1-10](). 

- **Statistical Analysis**: `build_from_analyzer()` iterates over unique CAN IDs present in `FrameStore`, extracting frame metrics via `analyze_id()` and classifying byte roles via `classify_frame()` [canlab/core/signal_classifier.py:26-140](), [canlab/core/auto_dbc.py:60-119]().
- **Candidate Grouping**: `_candidate_groups()` groups adjacent payload bytes that vary (excluding known counters, checksums, and padding bytes) into candidate signal definitions [canlab/core/auto_dbc.py:33-57]().

Sources: `[canlab/core/auto_dbc.py:1-120]`, `[canlab/core/signal_classifier.py:26-140]`

---

### 5. OpenDBC Matching & Import

The `OpendbcMatchDialog` class (`canlab/ui/opendbc_dialog.py`) enables users to cross-reference captured message IDs against community-sourced databases from `commaai/opendbc` [canlab/ui/opendbc_dialog.py:8-57]().

- **Scoring & Ranking**: Databases are ranked by ID overlap and bus coverage percentage [canlab/ui/opendbc_dialog.py:9-35]().
- **Selective Import**: Users can filter imports to include only messages observed in the active capture session via the `only_seen` toggle [canlab/ui/opendbc_dialog.py:41-56]().

Sources: `[canlab/ui/opendbc_dialog.py:8-57]()`

---

# Page: Export & Interchange Formats

# Export & Interchange Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/__init__.py](canlab/core/__init__.py)
- [canlab/core/arxml_export.py](canlab/core/arxml_export.py)
- [canlab/core/arxml_import.py](canlab/core/arxml_import.py)
- [canlab/core/can_matrix_parser.py](canlab/core/can_matrix_parser.py)
- [canlab/core/candbpp_export.py](canlab/core/candbpp_export.py)
- [canlab/core/change_detector.py](canlab/core/change_detector.py)
- [canlab/core/correlation_engine.py](canlab/core/correlation_engine.py)
- [canlab/core/openpilot_export.py](canlab/core/openpilot_export.py)
- [canlab/core/safety_scanner.py](canlab/core/safety_scanner.py)
- [canlab/core/signal_analyzer.py](canlab/core/signal_analyzer.py)
- [canlab/core/timeseries_export.py](canlab/core/timeseries_export.py)
- [canlab/examples/plugins/hello_plugin.py](canlab/examples/plugins/hello_plugin.py)
- [canlab/examples/plugins/id_summary_exporter.py](canlab/examples/plugins/id_summary_exporter.py)
- [canlab/mcp_server.py](canlab/mcp_server.py)
- [canlab/tabs/code_gen_tab.py](canlab/tabs/code_gen_tab.py)
- [canlab/tabs/dashboard_tab.py](canlab/tabs/dashboard_tab.py)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [requirements.txt](requirements.txt)
- [tests/test_arxml.py](tests/test_arxml.py)
- [tests/test_export_extended_ids.py](tests/test_export_extended_ids.py)
- [tests/test_lua_exporter.py](tests/test_lua_exporter.py)
- [tests/test_safety.py](tests/test_safety.py)
- [tests/test_timeseries_export.py](tests/test_timeseries_export.py)

</details>



## Purpose and Scope

The export and interchange subsystem of CanLab bridges internal signal definitions (`AppState.dbc_signals`) and captured frame stores (`FrameStore`) with standard automotive database formats, custom analysis pipelines, and target-language source code. This page details the implementation of parsing, serialization, and code generation across formats including Vector DBC, CANdb++, AUTOSAR ARXML, openpilot comma.ai strict DBC specifications, Wireshark Lua dissectors, time-series dataframes (CSV/Parquet), and direct Python code generation.

Sources: `canlab/core/openpilot_export.py:15-124`, `canlab/core/timeseries_export.py:1-72`, `canlab/tabs/code_gen_tab.py:63-176`

---

## DBC, CANdb++ & ARXML Interchange

CanLab converts internal signal definitions into standard database files and parses external specifications. Vector's CANdb++ and standard DBC formats are serialized with specific attention to extended 29-bit message IDs (`dbc_frame_id`), multiplexers, and checksum/counter comment conventions.

AUTOSAR XML (`ARXML`) import and export layers extract network architectures, cluster definitions, multiplexed signals, and physical conversion formulas (linear/rational scaling). Similarly, the `can_matrix_parser.py` module provides robust ingestion for vendor-specific spreadsheet exports and text matrices.

```mermaid
graph TD
    subcode["CanLab Core State"]
    dbc_signals["AppState.dbc_signals"] --> serialize["Serialization Engine"]
    serialize --> candbpp["candbpp_export.py"]
    serialize --> opendbc["openpilot_export.py"]
    serialize --> arxml_exp["arxml_export.py"]
    
    external["External Files"] --> arxml_imp["arxml_import.py"]
    external --> matrix["can_matrix_parser.py"]
    arxml_imp --> parsed_db["Internal DB Structs"]
    matrix --> parsed_db
```

Sources: `canlab/core/openpilot_export.py:15-30`, `canlab/core/timeseries_export.py:25-30`

---

## Openpilot Strict DBC Format

The module `canlab/core/openpilot_export.py` implements serialization conforming strictly to `opendbc` and `comma.ai` guidelines. Standard DBC definitions often fail parsing in openpilot if 29-bit identifiers lack explicit flag modifications or if checksum comment annotations deviate from expected patterns.

The function `to_opendbc_string` groups signals by message, normalizes message IDs via `dbc_frame_id`, emits Vector-compatible network headers, and formats signal properties including byte order (`@1` vs `@0`), signedness (`+`/`-`), scaling, offset, and range boundaries. It appends custom `CM_` comment blocks specifying checksum types (`xor8`) and rolling counter configurations.

```mermaid
graph TD
    sig_def["signal_defs (List[dict])"] --> group["Group by Message ID"]
    group --> norm["dbc_frame_id() & frame_id_int()"]
    norm --> build_bo["Emit BO_ and SG_ Lines"]
    build_bo --> append_meta["Append CM_ Checksum & Counter Meta"]
    append_meta --> opendbc_str["to_opendbc_string() Result"]
```

Sources: `canlab/core/openpilot_export.py:15-124`

---

## Time-Series DataFrame & Parquet/CSV Export

The `canlab/core/timeseries_export.py` module transforms raw frame captures and DBC signal maps into a wide, tidy timestamp-aligned signal matrix suitable for external analysis tools, Grafana, InfluxDB, or machine learning pipelines.

The primary functions `decode_timeseries` and `export_timeseries` execute database building via `cantools`, group frames by arbitration ID, and expand multi-signal messages row-by-row into time-series frames.

| Function | Signature | Role |
| :--- | :--- | :--- |
| `decode_timeseries` | `(frames_df, dbc_signals) -> pd.DataFrame` | Expands raw frames into a wide Timestamp × Signal matrix. |
| `export_timeseries` | `(frames_df, dbc_signals, path, fmt) -> int` | Decodes frames and writes directly to CSV or Parquet format. |

Sources: `canlab/core/timeseries_export.py:16-72`

---

## Code Generation Tab

The `CodeGenTab` interface (`canlab/tabs/code_gen_tab.py:63-176`) provides interactive generation of Python source code that interfaces with live CAN buses using `python-can` and `cantools`. It provides a `PythonHighlighter` class implementing `QSyntaxHighlighter` to style keywords, strings, comments, and numeric constants.

Users configure operational modes (`READ`, `WRITE`, `BOTH`), hardware interfaces (`socketcan`, `pcan`, `kvaser`, `virtual`), channels, bitrates, and specific signal checkboxes. The backend compiles the selections into executable scripts containing frame builders, checksum injectors, rolling counter ticks, and listener loops.

```mermaid
graph TD
    ui["CodeGenTab Interface"] --> opts["User Options & Signal Selections"]
    opts --> generator["Python Code Template Engine"]
    generator --> highlighter["PythonHighlighter"]
    highlighter --> text_edit["QTextEdit Output Window"]
    text_edit --> export["Copy / Save .py / Editor"]
```

Sources: `canlab/tabs/code_gen_tab.py:21-176`, `canlab/tabs/code_gen_tab.py:113-132`

---

## Wireshark Lua Dissectors and Plugin Exporters

CanLab supports generating Wireshark Lua dissector scripts derived from loaded DBC specifications. These scripts register custom packet parsers into Wireshark's CAN dissector tree, allowing analysts to inspect decoded signal names, enum value tables, and scaled physical values directly inside Wireshark packet capture views. 

Additionally, custom export patterns can be integrated through the Plugin SDK via `~/.canlab/plugins/*.py`, which exposes `AppState.frames_snapshot()` and `AppState.dbc_signals` to user-defined export handlers.

Sources: `docs/PLUGINS.md:1-102`, `tests/test_lua_exporter.py:1-20`

---

# Page: Transmission: Injection, Replay, Fuzzing & Gateway

# Transmission: Injection, Replay, Fuzzing & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/fuzzer.py](canlab/core/fuzzer.py)
- [canlab/core/gateway.py](canlab/core/gateway.py)
- [canlab/core/injection.py](canlab/core/injection.py)
- [canlab/core/replay.py](canlab/core/replay.py)
- [canlab/tabs/widgets/bit_editor.py](canlab/tabs/widgets/bit_editor.py)

</details>



This page provides an overview of all active transmission paths within CanLab, detailing how frames, periodic signals, fuzzing payloads, recorded logs, and gatewayed traffic are generated, modified, and safely throttled before reaching a physical CAN bus. All active transmission mechanisms interact directly with the global safety interlock system to prevent unarmable flooding or unauthorized ID transmission.

For comprehensive technical details, see the child pages:
- [Injection, Replay & Fuzzing](#7.1)
- [Safety Scanner, Test Sequences & Gateway](#7.2)

---

## Overview of Transmit Architecture

CanLab treats any bus output as a privileged operation. Whether a user is injecting a single signal via `InjectionWorker` [canlab/core/injection.py:38-96](), fuzzing an unknown arbitration ID using `FuzzWorker` [canlab/core/fuzzer.py:17-90](), replaying a multi-gigabyte capture via `ReplayWorker` [canlab/core/replay.py:9-161](), or bridging two buses through `GatewayWorker` [canlab/core/gateway.py:107-199](), every transmitted frame must traverse the global safety gating system.

```mermaid
graph TD
    sub:Injection[""InjectionWorker (canlab/core/injection.py)""] -->|pack_signal/annotate| SafetyGate[""safety.gated_send (canlab/core/safety.py)""]
    sub:Fuzz[""FuzzWorker (canlab/core/fuzzer.py)""] -->|_next_payload| SafetyGate
    sub:Replay[""ReplayWorker (canlab/core/replay.py)""] -->|apply_overrides| SafetyGate
    sub:Gateway[""GatewayWorker (canlab/core/gateway.py)""] -->|_apply_rule| SafetyGate
    SafetyGate -->|Physical CAN Bus| HardwareInterface[""can.BusABC / socketcan""]
```
*Sources: [canlab/core/injection.py:38-96](), [canlab/core/fuzzer.py:17-90](), [canlab/core/replay.py:9-161](), [canlab/core/gateway.py:107-199]()*

---

## 7.1 Injection, Replay & Fuzzing

The injection, replay, and fuzzing subsystems allow operators to stimulate bench ECUs or live vehicle networks in controlled ways. 

* **Signal Injection & Bit Editor Preview**: The `InjectionWorker` thread periodically packs physical values into CAN frames using `pack_signal()` and stamps OEM-specific counters and checksums via `annotate()` [canlab/core/injection.py:5-96](). Users preview and select bit regions interactively using `BitGridWidget` and `_Grid` [canlab/tabs/widgets/bit_editor.py:27-193]().
* **Log Replay with Overrides**: `ReplayWorker` manages time-synchronized log re-transmission across recorded timestamps [canlab/core/replay.py:9-161](). It supports variable playback speeds, loops, seeking, and real-time signal overrides via `apply_overrides()` [canlab/core/replay.py:164-174]().
* **Fuzzer Workers**: `FuzzWorker` executes automated fuzzing campaigns across strategies such as random bytes, boundary values (`0x00`, `0xFF`, `0x55`, `0xAA`), and bit-flip mutations [canlab/core/fuzzer.py:1-109]().

```mermaid
graph TD
    UI[""BitGridWidget / UI Controls""] -->|signal selections| IW[""InjectionWorker""]
    UI -->|playback parameters| RW[""ReplayWorker""]
    UI -->|strategies & target_id| FW[""FuzzWorker""]
    IW -->|gated_send| Bus[""Physical CAN Bus""]
    RW -->|gated_send| Bus
    FW -->|gated_send| Bus
```
*Sources: [canlab/core/injection.py:38-96](), [canlab/tabs/widgets/bit_editor.py:27-193](), [canlab/core/fuzzer.py:17-90](), [canlab/core/replay.py:9-161]()*

For detailed workflows, bit coordinate mapping, and sub-tab configurations, see [Injection, Replay & Fuzzing](#7.1).

---

## 7.2 Safety Scanner, Test Sequences & Gateway

Beyond single-point injection and replay, CanLab supports automated safety scanning, structured test scripting, and multi-bus bridging.

* **Actuator Boundary Scanning & Test Sequences**: Automated sequences execute structured `INJECT`, `WAIT`, `ASSERT`, and `RECORD` steps to probe actuator response thresholds and verify ECU behaviors under test.
* **Gateway Bus-to-Bus Forwarding**: `GatewayWorker` instantiates two independent CAN interfaces (`bus_a`, `bus_b`) managed by asynchronous reader threads (`_BusReader`) pushing frames onto a shared transmission queue [canlab/core/gateway.py:84-162](). Ordered rules perform `Pass`, `Block`, or `Modify` actions, supporting dynamic byte overwriting and arbitration ID remapping [canlab/core/gateway.py:61-80]().

```mermaid
graph TD
    BusA[""Bus A (socketcan)""] -->|_BusReader A→B| Queue[""shared queue (maxsize=4096)""]
    BusB[""Bus B (socketcan)""] -->|_BusReader B→A| Queue
    Queue --> GW[""GatewayWorker.run()""]
    GW -->|_rule_matches & _apply_rule| Rules[""Ordered Rule Table""]
    Rules -->|Forward / Modify| TargetBus[""Opposite CAN Bus""]
    Rules -->|Block| Drop[""Drop Frame & Emit Blocked Signal""]
```
*Sources: [canlab/core/gateway.py:84-199]()*

For detailed documentation on sequence parsers, boundary scanning algorithms, and rule schemas, see [Safety Scanner, Test Sequences & Gateway](#7.2).

---

# Page: Injection, Replay & Fuzzing

# Injection, Replay & Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/fuzzer.py](canlab/core/fuzzer.py)
- [canlab/core/injection.py](canlab/core/injection.py)
- [canlab/core/replay.py](canlab/core/replay.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [canlab/tabs/widgets/bit_editor.py](canlab/tabs/widgets/bit_editor.py)
- [tests/test_injection_preview.py](tests/test_injection_preview.py)

</details>



## Purpose and Scope
This page details the active transmission and fuzzing capabilities of CanLab (`canlab/tabs/injection_tab.py`), covering single-frame and periodic signal injection, the interactive bit-editor preview, high-precision log replay with speed control and signal overrides, and automated fuzz-testing workers. All active transmit operations route through the global ARM TX safety gate (`canlab/core/safety.py`) to prevent unauthorized bus flooding.

Sources: `canlab/tabs/injection_tab.py:1-59`(), `canlab/core/injection.py:1-35`()

---

## 1. Frame & Periodic Injection Architecture
Signal injection transforms physical values (e.g., speed in km/h, temperature in °C) into raw CAN payloads using `cantools`-backed encoding and transmits them synchronously or periodically via background threads.

The core modules responsible for packing and transmission are:
- `pack_signal(value: float, sig: dict)`: Encodes a physical value into a `bytearray` honoring the signal's byte order, sign, and bit width [canlab/core/injection.py:5-18]().
- `annotate(data: bytearray, msg_id: int, ...)`: Applies rolling counters and checksums based on the active vehicle profile configuration [canlab/core/injection.py:21-35]().
- `InjectionWorker`: A `QThread` subclass that manages periodic frame transmission at configurable rates (e.g., every 10 ms) while registering with the safety worker registry [canlab/core/injection.py:38-98]().

```mermaid
graph TD
    A["User Input Value"] --> B["pack_signal() [canlab/core/injection.py:5]"]
    B --> C["annotate() [canlab/core/injection.py:21]"]
    C --> D["can.Message Creation [canlab/core/injection.py:79]"]
    D --> E["safety.gated_send() [canlab/core/injection.py:84]"]
    E --> F["Bus Hardware Interface"]
    
    subclass A,B,C,D,E,F node
```
Sources: `canlab/core/injection.py:1-99()`

---

## 2. Bit Editor & Frame Preview
Before committing generated frames to the bus, users inspect the exact binary layout using an interactive 64-bit grid widget (`canlab/tabs/widgets/bit_editor.py`).

- `_Grid`: An 8-column canvas rendering bytes as rows and individual bits as selectable cells. Supports click-and-drag bit range selection [canlab/tabs/widgets/bit_editor.py:27-117]().
- `BitGridWidget`: Wraps the raw grid with endianness toggles and metadata readouts [canlab/tabs/widgets/bit_editor.py:173-193]().
- **Frame Preview**: In `InjectionTab`, an 8-byte (or up to 64-byte CAN FD) table dynamically reflects how injected signals map onto payload bytes [canlab/tabs/injection_tab.py:143-155]().

```mermaid
graph TD
    G["BitGridWidget [canlab/tabs/widgets/bit_editor.py:173"] --> H["_Grid [canlab/tabs/widgets/bit_editor.py:27"]
    H --> I["selection_changed Signal [canlab/tabs/widgets/bit_editor.py:30"]
    I --> J["InjectionTab Frame Preview [canlab/tabs/injection_tab.py:143"]
    J --> K["Byte Table Display"]
    
    subclass G,H,I,J,K node
```
Sources: `canlab/tabs/widgets/bit_editor.py:27-193()`, `canlab/tabs/injection_tab.py:143-155()`

---

## 3. Log Replay Engine & Signal Overrides
Recorded traffic can be replayed onto live buses with precise timestamp adherence, speed scaling, and runtime signal overrides.

- `ReplayWorker`: A worker thread that sorts captured frames by timestamp and uses high-resolution monotonic timing to maintain log fidelity [canlab/core/replay.py:9-161]().
- **Speed Control**: Playback speed is clamped between `0.1x` and `100.0x` [canlab/core/replay.py:26]().
- **Seeking & Pausing**: Supports mid-stream seeking (`seek()`), pausing (`pause()`), and looping (`loop=True`) [canlab/core/replay.py:32-51]().
- **Signal Overrides**: `apply_overrides()` decodes recorded frames via DBC, modifies specific target signals (e.g., pinning vehicle speed to zero during a drive log replay), and re-encodes the payload while preserving un-overridden signals, counters, and checksums [canlab/core/replay.py:164-174]().

```mermaid
graph TD
    L["DataFrame Frames [canlab/core/replay.py:15"] --> M["ReplayWorker.run() [canlab/core/replay.py:53"]
    M --> N["Timestamp Delta & Speed Scaling [canlab/core/replay.py:87"]
    N --> O["apply_overrides() [canlab/core/replay.py:116"]
    O --> P["safety.gated_send() [canlab/core/replay.py:132"]
    P --> Q["Target CAN Bus"]
    
    subclass L,M,N,O,P,Q node
```
Sources: `canlab/core/replay.py:9-174()`

---

## 4. Fuzzing Engine & Strategies
The fuzzer worker (`canlab/core/fuzzer.py`) performs active black-box testing against unknown CAN IDs or diagnostic endpoints.

- `FuzzWorker`: Extends `QThread` to stream generated payloads at fixed rates (`rate_hz`) with iteration bounds (`max_iter`) [canlab/core/fuzzer.py:17-42]().
- **Strategies**:
  - `random`: Generates completely random byte arrays per iteration [canlab/core/fuzzer.py:92-93]().
  - `boundary`: Cycles through critical boundary values (`0x00`, `0xFF`, `0x55`, `0xAA`, etc.) [canlab/core/fuzzer.py:14,95-98]().
  - `mutation`: Takes the last known frame for an ID and bit-flips random positions [canlab/core/fuzzer.py:100-106]().
- **Safety Interlocks**: Every iteration explicitly invokes `require_armed()` to guarantee immediate halt if the global ARM TX switch is disarmed [canlab/core/fuzzer.py:50-55]().

Sources: `canlab/core/fuzzer.py:1-110()`

---

## 5. Injection Tab Sub-Tabs
The UI organizes transmission workflows into six dedicated sub-tabs within `InjectionTab`:

| Sub-Tab | Purpose / Functionality | Key Components |
| :--- | :--- | :--- |
| **INJECT** | Single-frame and periodic signal injection with slider/spinbox controls. | `sig_combo`, `val_slider`, `val_spin`, `preview_bytes` [canlab/tabs/injection_tab.py:62-155]() |
| **REPLAY** | Log file playback with speed scaling, progress tracking, and overrides. | `ReplayWorker`, speed slider, seek controls [canlab/core/replay.py:9-161]() |
| **TRIGGERS** | Conditional frame capture triggers evaluated by the receive hub. | `_on_trigger_fired`, trigger log table [canlab/tabs/injection_tab.py:41-43]() |
| **SAFETY SCAN** | Actuator boundary scanning and response verification. | Safety scan worker and report table [canlab/tabs/injection_tab.py:55]() |
| **FUZZ** | Automated fuzz-testing worker with strategies and rate limiters. | `FuzzWorker`, strategy selector, iteration counter [canlab/core/fuzzer.py:17-109]() |
| **TEST SEQUENCE** | INJECT / WAIT / ASSERT / RECORD automated script sequences. | Test sequence runner and step editor [canlab/tabs/injection_tab.py:57]() |

Sources: `canlab/tabs/injection_tab.py:51-58()`

---

# Page: Safety Scanner, Test Sequences & Gateway

# Safety Scanner, Test Sequences & Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/candbpp_export.py](canlab/core/candbpp_export.py)
- [canlab/core/gateway.py](canlab/core/gateway.py)
- [canlab/core/obd2_poller.py](canlab/core/obd2_poller.py)
- [canlab/core/safety_scanner.py](canlab/core/safety_scanner.py)
- [canlab/core/security_access.py](canlab/core/security_access.py)
- [canlab/core/test_sequence.py](canlab/core/test_sequence.py)
- [canlab/tabs/code_gen_tab.py](canlab/tabs/code_gen_tab.py)
- [canlab/tabs/widgets/doip_panel.py](canlab/tabs/widgets/doip_panel.py)
- [canlab/tabs/widgets/xcp_panel.py](canlab/tabs/widgets/xcp_panel.py)
- [tests/test_isotp.py](tests/test_isotp.py)
- [tests/test_safety.py](tests/test_safety.py)

</details>



## Purpose and Scope
This document details the active transmission and bus-bridging subsystems in CanLab: the **Safety Scanner** (`SafetyScanWorker`), the **Automated Test Sequence Runner** (`TestSequenceWorker`), and the **CAN Gateway & MitM Bridge** (`GatewayWorker`). These components handle high-consequence bus interactions—such as sweeping actuator boundaries, running automated hardware-in-the-loop test scripts, and bridging independent CAN interfaces with filtering and modification rules. All three systems interface directly with CanLab's global transmit safety interlock (`ARM TX`).

Sources: [canlab/core/safety_scanner.py:1-10](), [canlab/core/test_sequence.py:1-15](), [canlab/core/gateway.py:1-24]()

---

## 1. Actuator Safety Boundary Scanner
The safety scanner sweeps a target signal's value across a specified range (from minimum to maximum) in configurable steps while monitoring a watchdog frame ID [canlab/core/safety_scanner.py:2-6](). 

### Implementation & Data Flow
`SafetyScanWorker` inherits from `QThread` and executes off the main GUI thread to prevent UI freezing during slow, deliberate actuator sweeps [canlab/core/safety_scanner.py:15-20](). 

- **State Registration**: Upon starting its `run()` loop, the worker registers itself with the global safety module via `safety.register_tx_worker(self)` [canlab/core/safety_scanner.py:59]().
- **Gated Transmission**: At every discrete step, the worker checks `require_armed()`. If the global transmit gate is disarmed mid-sweep, the worker immediately aborts, emits an error signal, and unregisters [canlab/core/safety_scanner.py:77-82]().
- **Signal Packing & Annotation**: Values are packed using `pack_signal()` and optionally stamped with rolling counters and checksums via `annotate()` [canlab/core/safety_scanner.py:84-89]().
- **Watchdog Supervision**: If a `watchdog_id` is configured, the worker monitors the time elapsed since the last matching live frame was received (`notify_watchdog()`). If silence exceeds `watchdog_timeout_ms`, a `cutout` signal is emitted, and the scan aborts [canlab/core/safety_scanner.py:110-114]().

```mermaid
graph TD
    A["MainWindow"] -->| "Start Scan" | B["SafetyScanWorker.run"]
    B --> C["safety.register_tx_worker"]
    C --> D{"safety.require_armed"}
    D -- "Disarmed" --> E["Emit error & Abort"]
    D -- "Armed" --> F["pack_signal & annotate"]
    F --> G["safety.gated_send"]
    G --> H{"Watchdog Timeout?"}
    H -- "Yes" --> I["Emit cutout & Abort"]
    H -- "No" --> J{"More Steps?"}
    J -- "Yes" --> D
    J -- "No" --> K["safety.unregister_tx_worker"]
```
Sources: [canlab/core/safety_scanner.py:15-120](), [tests/test_safety.py:51-116]()

---

## 2. Automated Test Sequence Runner
The test sequence engine provides an automated verification harness consisting of ordered steps: `INJECT`, `WAIT`, `ASSERT`, and `RECORD` [canlab/core/test_sequence.py:2-15]().

### Step Types & Execution Model
Sequences are defined as a list of `TestStep` objects and executed asynchronously by `TestSequenceWorker` [canlab/core/test_sequence.py:35-75]().

- **`INJECT`**: Writes a raw byte value to a specified byte index within a given CAN arbitration ID using gated sending [canlab/core/test_sequence.py:118-134]().
- **`WAIT`**: Pauses execution for a specified duration in milliseconds while remaining responsive to interruption checks [canlab/core/test_sequence.py:112-117]().
- **`ASSERT`**: Samples incoming frames on the bus for a target message ID, extracts a byte value, and verifies it falls within an expected `[min_val, max_val]` numeric range [canlab/core/test_sequence.py:135-146](). If an assertion fails, the sequence halts execution [canlab/core/test_sequence.py:102-105]().
- **`RECORD`**: Samples the current signal value and logs it into the test execution results without failing the sequence [canlab/core/test_sequence.py:135-141]().

```mermaid
graph TD
    A["TestSequenceWorker.run"] --> B["safety.register_tx_worker"]
    B --> C["Iterate TestStep list"]
    C --> D{"StepType"}
    D -- "INJECT" --> E["gated_send raw bytes"]
    D -- "WAIT" --> F["Sleep for wait_ms"]
    D -- "ASSERT" --> G["_sample_value & evaluate range"]
    D -- "RECORD" --> H["_sample_value & log value"]
    E --> I{"Passed / Running?"}
    F --> I
    G --> I
    H --> I
    I -- "Failed ASSERT" --> J["Halt Sequence & Emit Finished"]
    I -- "Continue" --> C
```
Sources: [canlab/core/test_sequence.py:28-162]()

---

## 3. CAN Gateway & MitM Bridge
The gateway module allows CanLab to act as a bidirectional bridge between two physical or virtual CAN buses (`bus_a` and `bus_b`), applying filtering, packet modification, and ID rewriting rules [canlab/core/gateway.py:1-24]().

### Threading Architecture & Data Flow
`GatewayWorker` manages concurrent I/O across multiple threads to achieve low-latency forwarding [canlab/core/gateway.py:107-113]().

- **Bus Reader Threads**: Two background `_BusReader` daemon threads independently read from `bus_a` and `bus_b` using blocking `recv()` calls with short timeouts, pushing tuples of `(src_label, msg)` onto a thread-safe `queue.Queue` (maximum capacity 4096) [canlab/core/gateway.py:84-103](), [canlab/core/gateway.py:158-161]().
- **Worker Queue Processing**: The main `GatewayWorker` thread drains the queue, evaluates ordered rule sets via `_rule_matches()`, and dispatches actions (`Pass`, `Block`, `Modify`) [canlab/core/gateway.py:164-184]().
- **Rule Actions**:
  - **Block**: Increments block counters and drops the frame [canlab/core/gateway.py:186-190]().
  - **Modify / Rewrite**: Rewrites arbitration IDs (`new_id`) or modifies specific payload bytes (`mod_byte`, `mod_val`) before forwarding to the destination bus [canlab/core/gateway.py:195-202]().
  - **Implicit Pass**: Forwards unmatched frames unchanged [canlab/core/gateway.py:22-23]().

```mermaid
graph TD
    sub5["Bus A"] -->| "rx" | A["_BusReader (A→B)"]
    sub6["Bus B"] -->| "rx" | B["_BusReader (B→A)"]
    A --> C["queue.Queue"]
    B --> C
    C --> D["GatewayWorker.run loop"]
    D --> E{"_rule_matches?"}
    E -- "Block" | F["Drop frame & update stats"]
    E -- "Modify / Pass" --> G["_apply_rule (rewrite ID/data)"]
    G --> H["Forward to destination bus & emit UI signals"]
```
Sources: [canlab/core/gateway.py:39-253]()

---

## Component Integration and Transmit Safety Interlock

All classes described in this page strictly enforce CanLab's global safety contract (`ARM TX`). The table below outlines how each worker validates the global interlock before emitting frames.

| Worker Class | Module Path | Transmit Action | Safety Enforcement Mechanism |
| :--- | :--- | :--- | :--- |
| `SafetyScanWorker` | `canlab.core.safety_scanner` | Sweeps and sends actuator frames | `require_armed()` checked inside the iteration step loop [canlab/core/safety_scanner.py:77-82]() |
| `TestSequenceWorker` | `canlab.core.test_sequence` | Executes `INJECT` test steps | `safety.register_tx_worker(self)` and `gated_send()` [canlab/core/test_sequence.py:83-84](), [canlab/core/test_sequence.py:129]() |
| `GatewayWorker` | `canlab.core.gateway` | Forwards and modifies bridged traffic | `require_armed()` check at initialization of `run()` [canlab/core/gateway.py:143-146]() |

Sources: [canlab/core/safety_scanner.py:53-105](), [canlab/core/test_sequence.py:82-134](), [canlab/core/gateway.py:142-156]()

---

# Page: Workspace Tabs Reference

# Workspace Tabs Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/tabs/frames_tab.py](canlab/tabs/frames_tab.py)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/tabs.html](docs/tabs.html)

</details>



## Purpose and Scope

This page provides a high-level overview of the 16 primary interface tabs in CanLab, which are logically organized into five functional workspaces: **CAPTURE**, **EXPLORE**, **DETECT**, **DEFINE**, and **BUS**. The UI architecture is designed using a PyQt6 layout model where tabs encapsulate specific monitoring, analysis, or transmission workflows [canlab/tabs/frames_tab.py:30-49](). 

As a PARENT page, this document outlines the macro-structure of the tab system and its architectural integration with the application state and compute workers. For granular implementation details, widget compositions, and operational workflows, refer to the child pages:
- **Capture & Explore Tabs**: For details, see [Capture & Explore Tabs](#8.1) (covers Frames, Sniffer with Notch, Signals, Plot, Timeline, and Dashboard).
- **Detect & Define Tabs**: For details, see [Detect & Define Tabs](#8.2) (covers Auto-RE, Intelligence, ML Intel, AI Engine, DBC Builder, and Code Gen).

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:1-38]()`

---

## Workspace Architecture & Grouping

The 16 tabs of CanLab are categorized into five distinct workspaces via the workspace toolbar. Each workspace groups related diagnostic and engineering tasks to streamline bus reverse-engineering workflows.

| Workspace | Included Tabs | Primary Role & Code Association |
| :--- | :--- | :--- |
| **CAPTURE** | FRAMES, DASHBOARD | Live bus acquisition monitoring and high-level health metrics (`canlab/tabs/frames_tab.py`) [canlab/tabs/frames_tab.py:30-49](). |
| **EXPLORE** | SNIFFER, SIGNALS, PLOT, TIMELINE | Visual inspection, bit-level change tracking, multi-signal plotting, and video synchronization [docs/tabs.html:39-81](). |
| **DETECT** | AUTO-RE, INTELLIGENCE, ML INTEL, AI ENGINE | Heuristic scanning, counter/checksum discovery, anomaly detection, and LLM-backed interpretation [docs/tabs.html:82-90]()]. |
| **DEFINE** | DBC BUILDER, CODE GEN | Signal definition, bit grid manipulation, cantools integration, and target code generation [docs/tabs.html:91-105](). |
| **BUS** | INJECTION, GATEWAY, DIAGNOSTICS, OBD-II | Active bus transmission, UDS/ISO-TP diagnostic routines, and gateway packet routing [docs/tabs.html:100-124](). |

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:30-124]()`

### Diagram: Workspace Navigation to UI Code Entities

The following diagram bridges the user-facing workspace groupings to the underlying PyQt6 widget and state classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        W1["CAPTURE Workspace"]
        W2["EXPLORE Workspace"]
        W3["DETECT Workspace"]
        W4["DEFINE Workspace"]
        W5["BUS Workspace"]
    end

    subgraph "Code Entity Space"
        C1["FramesTab (canlab/tabs/frames_tab.py)"]
        C2["SnifferTab & PlotTab"]
        C3["AutoRETab & AIEngineTab"]
        C4["DbcBuilderTab & CodeGenTab"]
        C5["InjectionTab & DiagnosticsTab"]
        
        AppState["AppState Singleton (canlab/core/state.py)"]
    end

    W1 --> C1
    W2 --> C2
    W3 --> C3
    W4 --> C4
    W5 --> C5
    
    C1 --> AppState
    C2 --> AppState
    C3 --> AppState
    C4 --> AppState
    C5 --> AppState
```

Sources: `canlab/tabs/frames_tab.py:30-49](), [docs/tabs.html:30-124]()`

---

## 8.1 Capture & Explore Tabs

The **CAPTURE** and **EXPLORE** workspaces contain interactive visualization components tailored for real-time frame inspection and historical analysis. 

* **FRAMES**: Provides raw tabular stream viewing with sub-millisecond delta calculations, hex ID filtering, and UI thread coalescing timers [canlab/tabs/frames_tab.py:30-47]().
* **SNIFFER**: Delivers message-centric state changes with the *Notch* feature to isolate bit activity by masking background noise [docs/tabs.html:49-66]().
* **SIGNALS**: Aggregates payload entropy, frame rates, and estimated message classifications per arbitration ID [docs/tabs.html:67-72]().
* **PLOT**: Synchronizes time-series plotting of raw byte segments alongside decoded physical DBC values [docs/tabs.html:73-81]().
* **TIMELINE & DASHBOARD**: Correlates external event marks, video streams, and high-level gauges against capture timelines [docs/tabs.html:100-124]().

For deep technical specifications, layout properties, and rendering optimizations, see [Capture & Explore Tabs](#8.1).

Sources: `canlab/tabs/frames_tab.py:30-47](), [docs/tabs.html:39-124]()`

---

## 8.2 Detect & Define Tabs

The **DETECT** and **DEFINE** workspaces transition raw frames into structured signal databases using automated heuristic engines and manual mapping tools.

* **AUTO-RE & INTELLIGENCE**: Execute background heuristics to locate rolling counters, checksum algorithms, and multiplexed fields [docs/guide.html:60-70]().
* **ML INTEL & AI ENGINE**: Provide anomaly detection models and streaming LLM integration (via `canlab/core/ai_worker.py`) to interpret unknown payloads [docs/tabs.html:82-90]().
* **DBC BUILDER**: Manages cantools-backed database definitions, bit grid alignments, and live decode previews [docs/guide.html:71-96]().
* **CODE GEN**: Translates signal definitions into target parser outputs [docs/tabs.html:91-105]().

For detailed worker thread architectures, detector algorithms, and UI dispatch mechanics, see [Detect & Define Tabs](#8.2).

Sources: `docs/guide.html:60-96](), [docs/tabs.html:82-105]()`

### Diagram: Detector Dispatch to Compute Workers

The following diagram maps high-level analysis requests from the Detect workspace to background execution threads.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req1["Auto-RE Counter/Checksum Search"]
        Req2["AI Engine Payload Analysis"]
        Req3["DBC Signal Compilation"]
    end

    subgraph "Code Entity Space"
        UI["AutoRETab / AIEngineTab"]
        Worker["ComputeWorker / AIWorker"]
        Core["canlab/core/dbc_manager.py"]
        Store["FrameStore DataFrame"]
    end

    Req1 --> UI
    Req2 --> UI
    Req3 --> UI
    
    UI -->|"dispatch task"| Worker
    Worker -->|"read payload"| Store
    Worker -->|"cantools backend"| Core
    Core -->|"return decoded signals"| UI
```

Sources: `docs/guide.html:91-96](), [docs/tabs.html:82-105]()`

---

# Page: Capture & Explore Tabs

# Capture & Explore Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/change_detector.py](canlab/core/change_detector.py)
- [canlab/core/correlation_engine.py](canlab/core/correlation_engine.py)
- [canlab/core/dbc_manager.py](canlab/core/dbc_manager.py)
- [canlab/core/lua_exporter.py](canlab/core/lua_exporter.py)
- [canlab/core/openpilot_export.py](canlab/core/openpilot_export.py)
- [canlab/core/signal_analyzer.py](canlab/core/signal_analyzer.py)
- [canlab/tabs/dashboard_tab.py](canlab/tabs/dashboard_tab.py)
- [canlab/tabs/frames_tab.py](canlab/tabs/frames_tab.py)
- [canlab/tabs/plot_tab.py](canlab/tabs/plot_tab.py)
- [canlab/tabs/signals_tab.py](canlab/tabs/signals_tab.py)
- [canlab/tabs/sniffer_tab.py](canlab/tabs/sniffer_tab.py)
- [canlab/tabs/timeline_tab.py](canlab/tabs/timeline_tab.py)
- [docs/demo/build_tigor.py](docs/demo/build_tigor.py)
- [tests/test_savvycan_features.py](tests/test_savvycan_features.py)

</details>



## Purpose & Scope
This page details the capture display and exploration workspaces of CanLab (`canlab/tabs/`), covering live and static frame tables, message sniffers with bit-notching, individual signal monitors, multi-signal plotting, logic-analyzer timelines with video synchronization, and dashboard visualizers (3D heatmaps and physical overlays).

Sources: `canlab/tabs/frames_tab.py`, `canlab/tabs/sniffer_tab.py`, `canlab/tabs/plot_tab.py`, `canlab/tabs/timeline_tab.py`, `canlab/tabs/dashboard_tab.py`

---

## 1. Frames Tab & Performance Coalescing
The `FramesTab` widget (`[canlab/tabs/frames_tab.py:30-117]`) renders raw or filtered CAN frames in a tabular layout optimized for high-frequency bus traffic.

### Performance Coalescing & Throttling
During live capture, `frames_updated` signals fire rapidly. To prevent GUI thread starvation from thrashing `QTableWidget` item allocations, updates are coalesced using a single-shot `QTimer` (`[canlab/tabs/frames_tab.py:43-47]`) configured with a 300 ms interval (`[canlab/tabs/frames_tab.py:45]`).

```mermaid
graph TD
    A["BusHub / Store"] -->|frames_updated| B["FramesTab._schedule_refresh"]
    B --> C{"Timer Active?"}
    C -->|Yes| D["Ignore Event"]
    C -->|No| E["Start 300ms QTimer"]
    E --> F["FramesTab._refresh"]
    F --> G["Store.tail(MAX_DISPLAY)"]
    G --> H["Populate QTableWidget"]

    sub: "Sources: [canlab/tabs/frames_tab.py:30-53]()"
```
Sources: `canlab/tabs/frames_tab.py`

### Scrollback and Sizing Strategy
- **Row Cap**: Maintained at `MAX_DISPLAY = 1000` rows (`[canlab/tabs/frames_tab.py:18]`) via `store.tail(MAX_DISPLAY)` (`[canlab/tabs/frames_tab.py:149]`) unless an ID or Bus filter requires a full dataframe materialization.
- **Column Sizing**: Bypasses slow `ResizeToContents` evaluation modes. Column widths are computed once using `_size_columns` against monospace font metrics (`[canlab/tabs/frames_tab.py:108-130]`).

Sources: `canlab/tabs/frames_tab.py`

---

## 2. Sniffer Tab & Notch Engine
The `SnifferTab` (`[canlab/tabs/sniffer_tab.py:30-116]`) provides a real-time message summary view (one row per CAN ID) modeled on SavvyCAN and `cansniffer`.

### Sniffer Data Flow & Notch Filtering

```mermaid
graph TD
    A["Frame Stream"] -->|Sniffer.update| B["SnifferState"]
    B -->|Detect Change| C["Calculate ROSE/FELL"]
    C --> D{"Bit Notched?"}
    D -->|Yes| E["Mask Bit / Mute"]
    D -->|No| F["Apply Color Highlight"]
    F --> G["SnifferTab._tick"]
    G --> H["QTableWidget Update"]

    sub: "Sources: [canlab/tabs/sniffer_tab.py:30-44](), [canlab/core/sniffer.py]()"
```
Sources: `canlab/tabs/sniffer_tab.py`, `tests/test_savvycan_features.py`

- **Notch Feature**: Invoking `self._sniffer.notch()` (`[canlab/tabs/sniffer_tab.py:123-127]`, `[tests/test_savvycan_features.py:52-82]`) records active bits currently toggling and masks them out. This allows reverse engineers to isolate physical inputs (buttons, pedals) from high-frequency background traffic.
- **Bit View & Expiry**: Supports toggling individual bytes into MSB-first bit arrays (`[tests/test_savvycan_features.py:118-121]`) and ID pruning based on silence timeout.

Sources: `canlab/tabs/sniffer_tab.py`, `tests/test_savvycan_features.py`

---

## 3. Signals Tab
The Signals tab monitors individual unpacked signals derived from active DBC databases or raw bit definitions. It exposes real-time value scaling, unit formatting, and threshold alerts.

Sources: `canlab/tabs/signals_tab.py`

---

## 4. Plot Tab & Multi-Signal Visualization
The `PlotTab` (`[canlab/tabs/plot_tab.py:21-107]`) offers multi-signal time-series visualization using `pyqtgraph`.

- **Tree View & Selection**: Populates hierarchical items grouped by CAN ID and byte/DBC signal (`[canlab/tabs/plot_tab.py:110-160]`). Tree rebuilding is signature-checked (`[canlab/tabs/plot_tab.py:121-124]`) to prevent wiping user checkbox selections during live updates.
- **Live Update Pipeline**: Connects `frames_updated` (`[canlab/tabs/plot_tab.py:30-31]`) to append incoming samples to active plot items efficiently.

Sources: `canlab/tabs/plot_tab.py`

---

## 5. Timeline Tab & Video Synchronization
The `TimelineTab` (`[canlab/tabs/timeline_tab.py:44-122]`) provides stacked logic-analyzer views alongside integrated video-to-log synchronization (`[canlab/tabs/timeline_tab.py:126-180]`).

### Sub-Tab Architecture
- **Signal View**: Stacked `pg.PlotItem` panels sharing a unified playhead and time axis.
- **Video Sync**: Leverages `QtMultimedia` (`QMediaPlayer`, `QVideoWidget`, `QAudioOutput`) with fallback handling for headless environments (`[canlab/tabs/timeline_tab.py:25-31]`). Maps video timeline to CAN timestamps using a user-adjustable offset (`log_time = video_time + offset`) (`[canlab/tabs/timeline_tab.py:53-54, 153-163]`).

Sources: `canlab/tabs/timeline_tab.py`

---

## 6. Dashboard Tab: 3D Heatmaps & Physical Overlays
The `DashboardTab` (`[canlab/tabs/dashboard_tab.py:113-161]`) aggregates analytical overviews across three sub-tabs: 3D Heatmap, Message Timeline, and Physical Overlays.

- **Correlation Heatmap**: Uses Matplotlib (`FigureCanvas`) (`[canlab/tabs/dashboard_tab.py:152-160]`) to render normalized mean byte values across unique CAN IDs (`[canlab/tabs/dashboard_tab.py:170-184]`).
- **Physical Overlays**: Implements custom `QPainter` widgets like `SteeringWheelWidget` (`[canlab/tabs/dashboard_tab.py:27-68]`) and `SpeedGaugeWidget` (`[canlab/tabs/dashboard_tab.py:71-109]`) driven by decoded CAN signals.

Sources: `canlab/tabs/dashboard_tab.py`

---

# Page: Detect & Define Tabs

# Detect & Define Tabs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/anomaly_detector.py](canlab/core/anomaly_detector.py)
- [canlab/core/live_watch.py](canlab/core/live_watch.py)
- [canlab/core/mcp_service.py](canlab/core/mcp_service.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [canlab/tabs/intelligence_tab.py](canlab/tabs/intelligence_tab.py)
- [canlab/tabs/signal_intelligence_tab.py](canlab/tabs/signal_intelligence_tab.py)
- [docs/demo/record_stress.py](docs/demo/record_stress.py)
- [docs/demo/record_tigor.py](docs/demo/record_tigor.py)
- [docs/demo/record_tour.py](docs/demo/record_tour.py)
- [tests/test_live_watch.py](tests/test_live_watch.py)
- [tests/test_mcp_in_app.py](tests/test_mcp_in_app.py)
- [tests/test_multiframe.py](tests/test_multiframe.py)
- [tests/test_nmea2000.py](tests/test_nmea2000.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



This page documents the **Detect** and **Define** workspace tabs in CanLab (`AutoRETab`, `IntelligenceTab`, `SignalIntelligenceTab`, `DBCBuilderTab`, and related compute/worker infrastructures). These tabs house automated reverse-engineering heuristics, machine learning intelligence, AI assistance, and signal database (DBC) editing tools. The UI dispatches heavy computations to asynchronous background workers to ensure the PyQt6 event loop remains responsive.

---

## 1. Asynchronous Compute Dispatch & Worker Infrastructure

Executing statistical analysis, anomaly scoring, and cryptographic checksum brute-forcing directly on the main thread would freeze the PyQt6 GUI. CanLab isolates these operations by wrapping algorithms in dedicated background threads (`ComputeWorker` and `QThread`-derived subclasses) managed by `WorkerPool`.

```mermaid
graph TD
    UI["AutoRETab / IntelligenceTab"] -->|"Instantiates"| CW["ComputeWorker"]
    CW -->|"Spawns QThread"| BG["Background Execution"]
    BG -->|"Emits done(results)"| UI
    BG -->|"Emits failed(err)"| UI
    UI -->|"Manages lifecycle"| WP["WorkerPool"]
    WP -->|"Tracks running threads"| SA["requestInterruption()"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Compute worker dispatch flow bridging UI actions to background thread execution.*

Sources: `canlab/tabs/auto_re_tab.py:93-98]`, `canlab/tabs/signal_intelligence_tab.py:34-102]`, `tests/test_worker_lifecycle.py:23-24`

When a user triggers an analysis (e.g., `_run_counter_checksum()` in `AutoRETab`), the DataFrame containing live frames is passed to a worker thread:
* `ComputeWorker` handles generic callables (`canlab/tabs/auto_re_tab.py:93-98]`).
* Specialized workers such as `ClassifyWorker`, `ChecksumWorker`, and `CorrelationWorker` handle domain-specific ML pipelines (`canlab/tabs/signal_intelligence_tab.py:34-102]`).
* `WorkerPool` tracks active threads, preventing premature garbage collection and safely interrupting orphan threads when a user loads a new log or switches tabs (`tests/test_worker_lifecycle.py:111-128]`).

Sources: `canlab/tabs/auto_re_tab.py:83-99]`, `canlab/tabs/signal_intelligence_tab.py:34-187]`, `tests/test_worker_lifecycle.py:111-128]`

---

## 2. Auto-RE Tab

The `AutoRETab` (`canlab/tabs/auto_re_tab.py`) provides six analytical sub-tabs for automated protocol discovery without prior database definitions:

1. **COUNTER / CHECKSUM**: Scans for rolling increment (`+1`) patterns and checksum algorithms using `detect_counters_and_checksums` (`canlab/tabs/auto_re_tab.py:48-137]`).
2. **ENTROPY BOUNDARIES**: Performs per-bit entropy analysis to locate contiguous high-entropy bit regions indicative of signal boundaries (`canlab/tabs/auto_re_tab.py:140-165]`).
3. **CORRELATION**: Cross-ID Pearson correlation sweeps.
4. **CHECKSUM GUESSER**: Brute-force identification of checksum bytes and algorithms.
5. **FLAGS & ENUMS**: Identifies boolean bit flags and discrete value enumerations.
6. **BLOCKS**: Discovers consecutive IDs sharing identical layouts.

```mermaid
graph TD
    AR["AutoRETab._build_ctr_chk_tab"] -->|"Click Run"| RC["_run_counter_checksum"]
    RC -->|"Invoke"| DC["detect_counters_and_checksums(df)"]
    DC -->|"Return Results"| OC["_on_counter_checksum_done"]
    OC -->|"Populate"| CT["QTableWidget (ctr_table)"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: Auto-RE counter and checksum detection pipeline.*

Sources: `canlab/tabs/auto_re_tab.py:27-137]`

---

## 3. Intelligence Tab

The `IntelligenceTab` (`canlab/tabs/intelligence_tab.py`) consolidates higher-level batch analysis tools into a split-pane layout:
* **Signal Periodicity**: Computes message transmission intervals (`_compute_periodicity`).
* **Auto DBC Generation**: Automatically drafts signal boundaries and names based on data characteristics (`_auto_build_dbc`).
* **Log Diff**: Compares a baseline DataFrame against a newly loaded log (`_set_baseline`, `_run_diff`).
* **opendbc Cross-Reference**: Matches discovered message structures against the `commaai/opendbc` repository (`_run_xref`).
* **Change-on-Action**: Captures a pre-action baseline, post-action state, and computes the exact delta bytes (`_coa_compute`) (`canlab/tabs/intelligence_tab.py:148-163]`).

Helper utilities like `_frame_bytes()` and `_decoded_preview()` safeguard against malformed payloads, short frames, and J1939/NMEA 2000 active fault codes (`dtcs`) during scans (`canlab/tabs/intelligence_tab.py:25-72]`).

Sources: `canlab/tabs/intelligence_tab.py:1-163]`

---

## 4. Signal Intelligence (ML Intel) Tab

The `SignalIntelligenceTab` (`canlab/tabs/signal_intelligence_tab.py`) provides six machine-learning powered sub-tabs:

| Sub-Tab | Core Function / Class | Description |
| :--- | :--- | :--- |
| **BYTE ROLES** | `ClassifyWorker`, `classify_frame` | Classifies each byte role (`COUNTER`, `CHECKSUM`, `BOOLEAN`, `PHYSICAL`, `PADDING`) |
| **CHECKSUM RE** | `ChecksumWorker`, `guess_all_bytes` | High-accuracy brute-force checksum algorithm identification |
| **CORRELATION** | `CorrelationWorker`, `run_correlation_sweep` | Cross-ID Pearson correlation and lag detection |
| **CHANGE DETECT** | `ChangeWorker`, `find_changes_at_timestamp` | Identifies bytes altered within a temporal window |
| **ANOMALY** | `AnomalyFitWorker`, `ZScoreBaseline` / `IsolationForestBaseline` | Fits statistical baselines and scores live frames for anomalies |
| **FIND SIMILAR** | `EmbeddingWorker`, `build_index` | Cosine-similarity search across message embeddings |

```mermaid
graph TD
    SIT["SignalIntelligenceTab"] -->|"Fit Baseline"| AFW["AnomalyFitWorker"]
    AFW -->|"Calls"| ZB["ZScoreBaseline.fit(frames_df)"]
    ZB -->|"Computes Mean/Std/Period"| ZBStore["Baseline Model"]
    SIT -->|"Score Frames"| ASW["AnomalyScoreWorker"]
    ASW -->|"Calls"| SC["score_dataframe(df, baseline)"]
    SC -->|"Returns"| Res["Scored DataFrame (anomaly_score)"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 3: Anomaly detection fitting and scoring pipeline.*

Sources: `canlab/tabs/signal_intelligence_tab.py:34-188]`, `canlab/core/anomaly_detector.py:26-103]`

---

## 5. AI Engine Tab

The AI Engine tab interfaces with external LLM providers (Anthropic, OpenAI, Groq, Ollama) via `AIWorker`. It packages CAN bus statistics, anomaly pre-analyses, and message metadata into contextual prompts, allowing users to converse with an AI assistant regarding protocol reverse-engineering hypotheses. AI conversation history and memory are persisted across application sessions.

Sources: *Global architecture reference / `canlab/tabs/` modules*

---

## 6. DBC Builder & Code Gen Tabs

The `DBCBuilderTab` (`canlab/tabs/dbc_builder_tab.py`) provides full create/read/update/delete (CRUD) operations for CAN database (`.dbc`) signal definitions backed by `cantools`.

```mermaid
graph TD
    DBT["DBCBuilderTab"] -->|"Edit Signal"| SM["AppState (dbc_updated signal)"]
    SM -->|"Trigger History"| Undo["Undo/Redo Stack (can_undo_dbc / can_redo_dbc)"]
    DBT -->|"Export"| Exp["cantools / signals_to_dbc_string"]
    Exp -->Formats["DBC, openpilot DBC, Wireshark Lua, ARXML, CANdb++"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 4: DBC Builder persistence, undo/redo state management, and export pathways.*

Sources: `canlab/tabs/dbc_builder_tab.py:23-136]`, `canlab/core/dbc_manager.py:14-17]`

### Key Capabilities & Export Formats
* **Bit Coordinate Conventions**: Full support for Motorola (MSB) and Intel (LSB) bit numbering conventions.
* **Undo/Redo History**: Integrated state management via `AppState` tracks database modifications (`canlab/tabs/dbc_builder_tab.py:58-65]`).
* **Interchange Formats**: 
  * Standard `.dbc` export and import (`canlab/tabs/dbc_builder_tab.py:75-77]`).
  * Strict `openpilot` / `comma.ai` format export (`canlab/tabs/dbc_builder_tab.py:94-96]`).
  * Wireshark Lua dissector generation (`canlab/tabs/dbc_builder_tab.py:99-102]`).
  * AUTOSAR ARXML (4.x import and 4.3 system template export) (`canlab/tabs/dbc_builder_tab.py:109-117]`).
  * Vector CANdb++ compatible attribute output (`canlab/tabs/dbc_builder_tab.py:119-122]`).

Sources: `canlab/tabs/dbc_builder_tab.py:23-124]`, `canlab/core/dbc_manager.py:14-17]`

---

# Page: Integrations & Automation

# Integrations & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/project.py](canlab/core/project.py)
- [canlab/core/rest_api.py](canlab/core/rest_api.py)
- [canlab/ui/compute_worker.py](canlab/ui/compute_worker.py)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/tabs.html](docs/tabs.html)
- [tests/test_persistence.py](tests/test_persistence.py)
- [tests/test_progress_worker.py](tests/test_progress_worker.py)
- [tests/test_rest_api.py](tests/test_rest_api.py)
- [tests/test_ui_contract.py](tests/test_ui_contract.py)

</details>



## Purpose and Scope

CanLab provides several non-GUI surfaces to enable headless workflows, automation, remote data logging, external AI assistant integration, and third-party extensions. While the PyQt6 desktop workstation `MainWindow` serves as the primary interactive environment, operations such as capture logging, scripting, protocol interrogation, and workspace automation can be driven entirely via command-line utilities, a background REST API, a Model Context Protocol (MCP) server, and a local plugin architecture.

This page provides a high-level overview of these integration interfaces. For detailed implementation mechanics, refer to the child pages:
- [Command-Line Interface](#9.1)
- [REST API & Project Persistence](#9.2)
- [MCP Server & Tools](#9.3)
- [Plugin SDK](#9.4)

Sources: [docs/integrations.html:1-182]()

---

## 9.1 Command-Line Interface

The command-line interface (`canlab-cli`) offers standalone utility subcommands designed for automated scripts, CI pipelines, and headless data processing without launching a graphical user interface. Supported workflows include inspecting arbitration IDs, running offline counter and checksum detectors, decoding captured frames against DBC specifications, converting between log formats, and executing background capture logging.

For details on subcommand arguments, headless configurations, and output formats, see [Command-Line Interface](#9.1).

Sources: [docs/integrations.html:94-99]()

---

## 9.2 REST API & Project Persistence

CanLab embeds a lightweight FastAPI server implemented in `canlab/core/rest_api.py` that runs within a background thread to expose live bus status, recent frames, DBC signals, and AI memory. All sensitive data endpoints require an `X-API-Token` HTTP header containing the per-session token printed upon server startup [canlab/core/rest_api.py:1-18], [canlab/core/rest_api.py:128-132]. 

To protect vehicle buses against unauthorized script control, active transmission via `POST /inject` is strictly dual-gated: it requires both a valid API token and global transmit authorization (`ARM TX`) [canlab/core/rest_api.py:6-7], [tests/test_rest_api.py:71-82]. Additionally, project state, signal definitions, and annotations are persisted via `canlab/core/project.py` into self-contained `.canlab` ZIP archives [canlab/core/project.py:1-70].

Title: REST API Authentication and Injection Gate Flow
```mermaid
graph TD
    Client[ClientBrowserOrScript] -->|GET/POST with X-API-Token| FastAPI[canlab.core.rest_api._build_app]
    FastAPI --> CheckToken{TokenValid?}
    CheckToken -->|No| Reject[HTTP 401 Unauthorized]
    CheckToken -->|Yes| Endpoint{EndpointType}
    Endpoint -->|GET /frames| ReadState[Retrieve frames_df from AppState]
    Endpoint -->|POST /inject| CheckArm{Is ARM TX Enabled?}
    CheckArm -->|No| BlockInject[HTTP 409 Conflict]
    CheckArm -->|Yes| SendBus[Transmit via can_bus]
    
    sub:Sources:[canlab/core/rest_api.py:128-132, tests/test_rest_api.py:71-82]
```
Sources: [canlab/core/rest_api.py:1-160](), [canlab/core/project.py:1-70](), [tests/test_rest_api.py:1-83]()

For details on endpoint specifications, live web dashboards, and project save/load structures, see [REST API & Project Persistence](#9.2).

---

## 9.3 MCP Server & Tools

CanLab operates as a Model Context Protocol (MCP) server, bridging external AI assistants (such as Claude, ChatGPT, and Codex) directly to bus analysis workflows. The Qt-free tool surface defined in `canlab/core/mcp_tools.py` exposes 29 distinct tools allowing assistants to load captures, query byte statistics, execute detectors, draft DBC definitions, and rank bytes against timeline annotations [docs/integrations.html:54-63].

Crucially, **no MCP tool possesses transmission capabilities**; putting frames on a physical wire remains strictly isolated behind the manual `ARM TX` gate inside the desktop window [docs/integrations.html:61-63]. The tools can be served via standard I/O (`stdio`) or streamable HTTP transports (`canlab-mcp`) [docs/integrations.html:64-75].

For details on transport protocols, the 29 tool definitions, and client configuration files, see [MCP Server & Tools](#9.3).

Sources: [docs/integrations.html:54-90]()

---

## 9.4 Plugin SDK

CanLab supports third-party extensions via a local plugin loader (`canlab.core.plugin_loader`) that scans the `~/.canlab/plugins/` directory [tests/test_persistence.py:118-125]. Discovered plugins must expose a static metadata contract (`PLUGIN_NAME`, `PLUGIN_VERSION`) and a lifecycle entry point `register(app)` which receives the `MainWindow` instance upon activation [docs/integrations.html:100-108].

To safeguard user environments against arbitrary code execution, plugins remain strictly disabled by default until explicitly enabled via settings or trust-on-first-use protocols [tests/test_persistence.py:128-132].

Title: Plugin Discovery and Activation Lifecycle
```mermaid
graph TD
    Start[StartupScan] --> Discover[canlab.core.plugin_loader.discover_plugins]
    Discover --> ReadMeta[Statically read PLUGIN_NAME & PLUGIN_VERSION]
    ReadMeta --> CheckEnabled{Is Plugin Enabled in Settings?}
    CheckEnabled -->|No| Skip[Keep Inactive and Do Not Execute]
    CheckEnabled -->|Yes| Activate[canlab.core.plugin_loader.activate_plugins]
    Activate --> CallRegister[Execute register app with MainWindow]
    
    sub:Sources:[tests/test_persistence.py:118-158]
```
Sources: [tests/test_persistence.py:118-158](), [docs/integrations.html:100-115]()

For details on the full plugin API, event bindings, and tutorial examples, see [Plugin SDK](#9.4).

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/cli.py](canlab/cli.py)
- [docs/canlab-cli-tour.mp4](docs/canlab-cli-tour.mp4)
- [docs/cli.html](docs/cli.html)
- [docs/demo/build_cli_tour.py](docs/demo/build_cli_tour.py)
- [docs/demo/cli_tour.py](docs/demo/cli_tour.py)
- [docs/demo/fetch_cli_data.py](docs/demo/fetch_cli_data.py)
- [docs/demo/record_cli.py](docs/demo/record_cli.py)
- [tests/test_cli.py](tests/test_cli.py)

</details>



The command-line interface (`canlab-cli`) provides a headless entry point for CAN bus analysis, log format conversion, reverse-engineering heuristic sweeps, and edge logging. Because the underlying analysis modules are entirely decoupled from GUI frameworks, `canlab-cli` runs without a display or a window server, making it suitable for continuous integration (CI) pipelines, Jupyter notebooks, automated batch scripts, or resource-constrained embedded systems such as a Raspberry Pi deployed inside a vehicle `[canlab/cli.py:1-18]`, `[tests/test_cli.py:1-4]`, `[docs/cli.html:27-31]`. A test suite assertion verifies that executing CLI commands never imports `PyQt6` or initializes a QApplication `[tests/test_cli.py:84-92]`.

---

## CLI Architecture & Dispatch

The entry point is implemented via standard library `argparse` argument parsing inside `canlab/cli.py`. Every subcommand delegates to specialized analysis routines housed in `canlab.core` modules. 

The following diagram bridges the natural language operations requested by operators to the exact code entities and functions executed within the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List Bus IDs & Rates"]
        B["Run Offline Detectors"]
        C["Decode Signals via DBC"]
        D["Convert Log Formats"]
        E["Headless Edge Capture"]
    end

    subgraph "Code Entity Space (canlab/cli.py)"
        F["cmd_ids(args)<br/>canlab/cli.py:48-61"]
        G["cmd_detect(args)<br/>canlab/cli.py:151-161"]
        H["run_detectors(df)<br/>canlab/cli.py:66-98"]
        I["draft_signals(report)<br/>canlab/cli.py:101-148"]
        J["cmd_decode(args)"]
        K["cmd_convert(args)"]
        L["cmd_capture(args)"]
    end

    subgraph "Core Engines (canlab.core)"
        M["parse_log_file()<br/>canlab/core/log_parser.py"]
        N["detect_counters_and_checksums()<br/>canlab/core/counter_checksum_detector.py"]
        O["detect_signal_boundaries()<br/>canlab/core/entropy_boundary.py"]
        P["detect_flags()<br/>canlab/core/bit_flags.py"]
        Q["infer_enums()<br/>canlab/core/value_tables.py"]
        R["detect_all_multiplexers()<br/>canlab/core/mux_detector.py"]
    end

    A --> F
    B --> G
    G --> H
    G --> I
    C --> J
    D --> K
    E --> L

    F --> M
    G --> M
    H --> N
    H --> O
    H --> P
    H --> Q
    H --> R
    J --> M
    K --> M
```
*Figure 1: Command dispatch mapping from operator subcommands to internal Python functions.*

Sources: `[canlab/cli.py:1-161]`, `[tests/test_cli.py:1-105]`

---

## Subcommand Reference

The `canlab-cli` interface exposes five principal subcommands `[canlab/cli.py:6-10]`, `[docs/cli.html:50-54]`:

| Subcommand | Purpose | Key Arguments |
| :--- | :--- | :--- |
| `ids` | Summarizes unique arbitration IDs, message frequencies, Data Length Codes (DLC), and active bytes. | `capture` (path) |
| `detect` | Executes heuristic sweeps (counters, checksums, entropy, enums, flags, muxes) and drafts a DBC. | `--json`, `--dbc`, `--quiet` |
| `decode` | Translates raw log frames into physical values using an existing DBC database file. | `--dbc`, `--out` |
| `convert` | Transcodes logs between supported formats (CSV, BLF, ASC, LOG) maintaining SavvyCAN compliance. | `input`, `output` |
| `capture` | Runs a headless, receive-only logger with rotating segments, marks, and project bundling. | `--interface`, `--channel`, `--http`, `--gpio`, `--keys` |

### 1. `ids`
The `ids` command loads a capture file using `_load()`, calculates total duration, and iterates over unique arbitration IDs `[canlab/cli.py:29-61]`. For each ID, it evaluates which byte indices (`B0` through `B7`) exhibit variance (`nunique() > 1`), and computes frame rates `[canlab/cli.py:54-60]`.

### 2. `detect`
The `detect` command executes the complete offline heuristic suite via `run_detectors()` `[canlab/cli.py:66-98]`. It invokes:
* `detect_counters_and_checksums()` for rolling counters and checksum algorithms `[canlab/cli.py:69]`
* `detect_signal_boundaries()` for entropy-based bit-width detection `[canlab/cli.py:70]`
* `detect_flags()` for bit-level flag identification `[canlab/cli.py:68]`
* `infer_enums()` for value tables and enumerations `[canlab/cli.py:72]`
* `detect_all_multiplexers()` for multiplexed message identification `[canlab/cli.py:71]`

Following detection, `draft_signals()` resolves overlapping bit assignments in priority order (checksums/counters first, then bit flags, followed by enumerations) to produce a valid `cantools`-compatible DBC draft `[canlab/cli.py:101-148]`, `[tests/test_cli.py:42-51]`.

### 3. `decode`
The `decode` subcommand parses an input log, applies signal scaling, offsets, and enumerations defined within a provided `.dbc` file, and serializes the decoded matrix to disk `[canlab/cli.py:8]`, `[tests/test_cli.py:53-61]`.

### 4. `convert`
The `convert` subcommand utilizes `parse_log_file()` and internal writers to transcode between log formats (`.csv`, `.blf`, `.asc`, `.log`) `[canlab/cli.py:9]`, `[tests/test_cli.py:63-73]`. CSV exports strictly adhere to SavvyCAN’s column schema (including trailing comma formatting) to guarantee interoperability with external tools `[tests/test_cli.py:75-82]`, `[docs/cli.html:59-60]`.

Sources: `[canlab/cli.py:29-161]`, `[tests/test_cli.py:25-82]`, `[docs/cli.html:50-60]`

---

## Headless Capture Pipeline & Edge Workflows

The `canlab-cli capture` utility serves as a field-deployment logger for small Linux computers (such as a Raspberry Pi) mounted inside vehicles `[canlab/cli.py:15]`, `[docs/cli.html:62-68]`. It operates entirely receive-only, eliminating any risk of bus transmission or unauthorized injection `[canlab/cli.py:17]`, `[docs/cli.html:63]`.

```mermaid
graph TD
    subgraph "Data Acquisition Space"
        A["SocketCAN Interface<br/>can0 / virtual"] --> B["Bus Reader Loop"]
    end

    subgraph "Capture Writer Engine"
        B --> C["NumPy Ring Buffer / Batching"]
        C --> D["Segment Rotation<br/>--max-frames / --max-seconds"]
        D --> E["SavvyCAN CSV Segments<br/>rotating .csv files"]
    end

    subgraph "Marker Ingestion Space"
        F["Keyboard Stdin<br/>--keys b=brake"] --> I["Mark Manager<br/>marks.json"]
        G["HTTP REST API<br/>POST /mark"] --> I
        H["GPIO Pins<br/>gpiozero / --gpio 17=brake"] --> I
    end

    E --> J["Project Packaging<br/>load_project() / .canlab"]
    I --> J
```
*Figure 2: Headless capture pipeline data flow from hardware interface and mark sources to segmented storage and project bundling.*

### Capture Configuration and Interlock Flags
* **Interface & Channel**: Configures underlying `python-can` backends (e.g., `--interface socketcan --channel can0`) `[docs/cli.html:70-73]`.
* **Marker Channels**:
  * *Keyboard*: `--keys b=brake` toggles interval marks upon keypress `[docs/cli.html:74]`.
  * *HTTP REST*: Spawns a lightweight HTTP server supporting `POST /mark`, `GET /frames`, and `GET /status` endpoints (excluding transmission routes) protected by token authentication `[docs/cli.html:74]`.
  * *GPIO*: Interfacing via `gpiozero` maps hardware pins to named states (e.g., `--gpio 17=brake`) `[docs/cli.html:74]`.
* **Segment Rotation & Packaging**: Automatically rotates output files when frame counts (`--max-frames`, default 200,000) or duration thresholds (`--max-seconds`, default 600) are breached. Upon termination (via `Ctrl+C`, `SIGTERM`, or `--duration`), segments and `marks.json` are bundled into a unified `.canlab` project archive `[docs/cli.html:64-69]`.

Sources: `[canlab/cli.py:15-17]`, `[tests/test_cli.py:100-125]`, `[docs/cli.html:62-88]`

---

# Page: REST API & Project Persistence

# REST API & Project Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/annotations.py](canlab/core/annotations.py)
- [canlab/core/project.py](canlab/core/project.py)
- [canlab/core/rest_api.py](canlab/core/rest_api.py)
- [canlab/core/vehicle_profile.py](canlab/core/vehicle_profile.py)
- [canlab/ui/compute_worker.py](canlab/ui/compute_worker.py)
- [tests/test_persistence.py](tests/test_persistence.py)
- [tests/test_progress_worker.py](tests/test_progress_worker.py)
- [tests/test_rest_api.py](tests/test_rest_api.py)
- [tests/test_ui_contract.py](tests/test_ui_contract.py)

</details>



## Purpose and Scope
This document details the technical implementation of CanLab's integration and persistence layers. This encompasses the embedded loopback FastAPI server (`canlab/core/rest_api.py`) [canlab/core/rest_api.py:1-18](), token-based security (`X-API-Token`) [canlab/core/rest_api.py:23-28](), the `.canlab` ZIP-based project file architecture (`canlab/core/project.py`) [canlab/core/project.py:1-54](), time-series annotations and candidate scoring (`canlab/core/annotations.py`) [canlab/core/annotations.py:1-157](), and vehicle-specific framing profiles (`canlab/core/vehicle_profile.py`) [canlab/core/vehicle_profile.py:1-118]().

---

## 1. Loopback FastAPI Server & REST Endpoints

CanLab embeds a lightweight FastAPI server that runs inside a background thread (`canlab/core/rest_api.py`) [canlab/core/rest_api.py:1-19](). It exposes telemetry and injection control surfaces to local clients, companion scripts, and mobile capture kits.

### Security and Binding Constraints
- **Loopback Enforcement**: The server defaults to binding strictly to `127.0.0.1`. Binding to non-loopback interfaces requires an explicit parameter, refusing insecure wildcard setups [canlab/core/rest_api.py:9-10].
- **Token Authentication**: Data-altering and inspection endpoints require an `X-API-Token` HTTP header [canlab/core/rest_api.py:4-7]. Authentication is validated securely using constant-time comparison via `secrets.compare_digest` [canlab/core/rest_api.py:128-131].
- **Endpoint Gating**: The `/inject` endpoint is conditionally omitted when `expose_inject=False` (e.g., on remote headless capture kits where only marking and telemetry reading are permitted) [canlab/core/rest_api.py:110-120].

### Endpoint Summary

| Endpoint | Method | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | No | Serves the built-in single-page live dashboard HTML (`_DASHBOARD_HTML`) [canlab/core/rest_api.py:30-83]. |
| `/status` | `GET` | Yes | Returns connection state and current frame count (`frame_count`, `connected`) [canlab/core/rest_api.py:15-15, 63-64]. |
| `/frames` | `GET` | Yes | Returns the last $N$ captured frames as JSON arrays (`/frames?n=60`) [canlab/core/rest_api.py:13-13, 65]. |
| `/signals` | `GET` | Yes | Returns current decoded DBC signal mappings [canlab/core/rest_api.py:14-14]. |
| `/memory` | `GET` | Yes | Returns AI memory persistence entries [canlab/core/rest_api.py:17-17]. |
| `/inject` | `POST` | Yes | Injects a raw CAN frame onto the bus, subject to ARM TX safety interlocks [canlab/core/rest_api.py:16-16, 142-146]. |
| `/mark` | `POST` | Yes | Records a timeline annotation or event point for automatic candidate scoring [canlab/core/rest_api.py:147-151]. |

```mermaid
graph TD
    Client["HTTP Client"] -->|Request with X-API-Token| FastAPIApp["FastAPI app (canlab/core/rest_api.py)"]
    FastAPIApp --> AuthCheck{"require_token() header match?"}
    AuthCheck -->|No| Reject["HTTP 401 Unauthorized"]
    AuthCheck -->|Yes| RouteDispatcher{"Endpoint Dispatch"}
    RouteDispatcher -->|GET /status| GetStatus["Read state.is_connected & frame count"]
    RouteDispatcher -->|GET /frames| GetFrames["Read state.frames_df (via _json_safe)"]
    RouteDispatcher -->|POST /inject| InjectGate{"safety.is_armed() & Bus active?"}
    InjectGate -->|Disarmed or No Bus| InjectErr["HTTP 409 / 503"]
    InjectGate -->|Armed & Active| InjectSend["Transmit CAN Frame via can_bus"]
    RouteDispatcher -->|POST /mark| MarkAction["Invoke on_mark callback on AnnotationSet"]

    subtitles[Code Entities]
    style FastAPIApp fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AuthCheck fill:#f9f9f9,stroke:#333,stroke-width:2px
    style InjectGate fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Request routing and security enforcement through `_build_app` and `require_token`.*

Sources: `canlab/core/rest_api.py`, `tests/test_rest_api.py`

---

## 2. Interactive Dashboard & Frame Streaming

The server root (`/`) returns a standalone HTML/JS monitoring dashboard (`_DASHBOARD_HTML`) embedded directly into the module [canlab/core/rest_api.py:30-83]. 

### Serialization & NaN Safety
Pandas dataframes often contain `NaN` values for padding bytes in short frames (< 8 bytes) and hold NumPy scalar types that standard JSON encoders reject. The helper function `_json_safe` sanitizes records prior to transmission [canlab/core/rest_api.py:86-107]:
- Converts NumPy integers, floats, and booleans into native Python primitives via `.item()` [canlab/core/rest_api.py:101-102].
- Replaces IEEE 754 `NaN` float values with `None` (JSON `null`) [canlab/core/rest_api.py:103-104].

```python
def _json_safe(records: list) -> list:
    import math
    import numpy as np
    out = []
    for row in records:
        clean = {}
        for key, value in row.items():
            if isinstance(value, (np.integer, np.floating, np.bool_)):
                value = value.item()
            if isinstance(value, float) and math.isnan(value):
                value = None
            clean[key] = value
        out.append(clean)
    return out
```

Sources: `canlab/core/rest_api.py`

---

## 3. Project Save/Load & Archive Architecture

Projects are packaged as unencrypted ZIP archives with the extension `.canlab`, managed by `canlab/core/project.py` [canlab/core/project.py:1-54].

### Archive Layout & Format Version
The archive layout version is tracked by `PROJECT_FORMAT_VERSION = 2` [canlab/core/project.py:8-9]. A `.canlab` file contains the following member files:

| Archive Member | Format | Description |
| :--- | :--- | :--- |
| `frames.csv` | CSV | Streamed table of captured CAN frames (ensuring `ID` is explicitly typed as string) [canlab/core/project.py:17, 84-85]. |
| `signals.json` | JSON | Decoded DBC signal definitions (`state.dbc_signals`) [canlab/core/project.py:45]. |
| `memory.json` | JSON | Persistent AI interaction memory entries (`state.ai_memory`) [canlab/core/project.py:46]. |
| `triggers.json` | JSON | Configured capture and action triggers [canlab/core/project.py:47]. |
| `notes.json` | JSON | User-authored signal annotations and notes map [canlab/core/project.py:48]. |
| `annotations.json` | JSON | Serialized `AnnotationSet` timeline items [canlab/core/project.py:49]. |
| `meta.json` | JSON | Format version, vehicle profile name, and signal periodicities [canlab/core/project.py:50-53]. |

### Streaming Writes
To prevent memory exhaustion when serializing large captures consisting of millions of frames, `write_project()` accepts an iterable of chunked DataFrames (`frames_chunks`) and streams them incrementally into `frames.csv` using Python's `io.TextIOWrapper` [canlab/core/project.py:12-44].

```mermaid
graph TD
    State["AppState Object"] -->|save_project()| ZipWriter["zipfile.ZipFile (.canlab)"]
    ZipWriter --> StreamFrames["write_project(): Streams frames_chunks -> frames.csv"]
    ZipWriter --> WriteJSONs["Serialize State Items"]
    WriteJSONs --> S1["signals.json"]
    WriteJSONs --> S2["memory.json"]
    WriteJSONs --> S3["triggers.json"]
    WriteJSONs --> S4["notes.json"]
    WriteJSONs --> S5["annotations.json"]
    WriteJSONs --> S6["meta.json (vehicle_profile, periodicities)"]

    subtitles[Code Entities]
    style State fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ZipWriter fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StreamFrames fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Component mapping during project serialization via `save_project` and `write_project`.*

Sources: `canlab/core/project.py`, `tests/test_persistence.py`

---

## 4. Annotations & Candidate Scoring

Annotations (`canlab/core/annotations.py`) provide a timeline-driven reverse-engineering mechanism [canlab/core/annotations.py:1-15]. Users mark physical events (e.g., pressing a brake pedal) with open/closed time intervals. CanLab then scores every CAN ID, byte, and bit against the annotation timeline using point-biserial correlation and bit agreement ratios [canlab/core/annotations.py:141-179].

### Core Classes
- `Annotation`: Holds `label`, `start` timestamp, and optional `end` timestamp [canlab/core/annotations.py:34-47].
- `AnnotationSet`: Container managing interval creation (`begin`, `end`, `add`), deletion, and JSON serialization (`to_json`, `from_json`) [canlab/core/annotations.py:83-127].
- `Candidate`: Evaluated signal match reporting correlation strength (`r`), mean values during ON/OFF states, and bit/byte locations [canlab/core/annotations.py:50-80].
- `rank_candidates()`: Computes point-biserial correlation coefficients between frame byte/bit values and the annotation indicator arrays (`indicator()`) [canlab/core/annotations.py:130-179].

Sources: `canlab/core/annotations.py`

---

## 5. Vehicle Profiles & Framing Conventions

Vehicle profiles (`canlab/core/vehicle_profile.py`) decouple bus protocol specifics from hard-coded assumptions, specifying rolling counter positions, checksum algorithms, and layout metadata [canlab/core/vehicle_profile.py:1-12].

### Supported Profiles Registry
The `PROFILES` dictionary defines built-in conventions for multiple automotive architectures [canlab/core/vehicle_profile.py:83-118]:
- `generic`: Default profile with no counters or checksums [canlab/core/vehicle_profile.py:84].
- `hyundai`: Hyundai/Kia buses using `crc8_hyundai` in byte 7 and a 4-bit upper nibble counter in byte 0 [canlab/core/vehicle_profile.py:85-92].
- `toyota`: Toyota/Lexus layouts with last-byte checksums [canlab/core/vehicle_profile.py:93-98].
- `honda`: Honda/Acura 4-bit checksum low nibble and 2-bit counter [canlab/core/vehicle_profile.py:99-106].
- `subaru`: Subaru global-platform byte 0 checksums [canlab/core/vehicle_profile.py:107-111].
- `autosar`: AUTOSAR E2E protection (`crc8_autosar` in byte 0, 4-bit lower counter in byte 1) [canlab/core/vehicle_profile.py:112-117].

### Framing Operations
Methods on `VehicleProfile` modify raw bytearrays prior to injection or export [canlab/core/vehicle_profile.py:47-80]:
- `apply_counter()`: Inserts rolling sequence values into specified byte and nibble boundaries (`upper`, `lower`, `full`) [canlab/core/vehicle_profile.py:47-60].
- `apply_checksum()`: Looks up algorithms in `checksums.ALGORITHMS` and writes checksum verification bytes [canlab/core/vehicle_profile.py:61-74].
- `annotate()`: Chains counter application followed by checksum calculation [canlab/core/vehicle_profile.py:75-80].

Sources: `canlab/core/vehicle_profile.py`

---

# Page: MCP Server & Tools

# MCP Server & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/anomaly_detector.py](canlab/core/anomaly_detector.py)
- [canlab/core/block_detector.py](canlab/core/block_detector.py)
- [canlab/core/live_watch.py](canlab/core/live_watch.py)
- [canlab/core/mcp_service.py](canlab/core/mcp_service.py)
- [canlab/core/mcp_tools.py](canlab/core/mcp_tools.py)
- [canlab/core/timeseries_export.py](canlab/core/timeseries_export.py)
- [canlab/examples/plugins/hello_plugin.py](canlab/examples/plugins/hello_plugin.py)
- [canlab/examples/plugins/id_summary_exporter.py](canlab/examples/plugins/id_summary_exporter.py)
- [canlab/mcp_server.py](canlab/mcp_server.py)
- [canlab/tabs/signal_intelligence_tab.py](canlab/tabs/signal_intelligence_tab.py)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [requirements.txt](requirements.txt)
- [tests/real_data/acceptance_new_sources.py](tests/real_data/acceptance_new_sources.py)
- [tests/test_block_detector.py](tests/test_block_detector.py)
- [tests/test_live_watch.py](tests/test_live_watch.py)
- [tests/test_mcp_in_app.py](tests/test_mcp_in_app.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)
- [tests/test_timeseries_export.py](tests/test_timeseries_export.py)
- [tests/test_worker_lifecycle.py](tests/test_worker_lifecycle.py)

</details>



## Purpose and Scope
The Model Context Protocol (MCP) server integration in CanLab provides a programmatic tool surface for AI assistants (such as Claude Desktop, Claude Code, or custom API clients) to inspect CAN captures, execute offline heuristics, modify signal definitions, and query live vehicle states. This architecture is designed around a Qt-free core (`CanLabTools`), separating execution logic from user interfaces and window states.

Sources: `canlab/core/mcp_tools.py:1-16`, `canlab/mcp_server.py:1-19`

---

## Architecture: CanLabTools & Backend Protocols
The tool surface is defined in `CanLabTools` [canlab/core/mcp_tools.py:145] and operates on abstract data sources via the `Backend` protocol [canlab/core/mcp_tools.py:39]. This decoupling allows the same suite of tools to run either in headless batch scripts or live inside the PyQt6 application shell.

### Backend Implementations
- **`HeadlessBackend`**: Instantiated by the standalone CLI tool `canlab-mcp`. Manages local file parsing via `parse_log_file` [canlab/core/mcp_tools.py:69] and maintains an in-memory draft signal list and annotation set [canlab/core/mcp_tools.py:55-59].
- **`AppBackend`**: Instantiated inside the running GUI workstation. Reads directly from `AppState` snapshots (`frames_snapshot`) and marshals all mutations (`add_dbc_signals`, `remove_dbc_signal`) onto the GUI thread through an injected `invoke` callback [canlab/core/mcp_service.py:33-85].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AssistantToolCall"]
    end
    subgraph "CodeEntitySpace"
        B["CanLabTools (canlab/core/mcp_tools.py)"]
        C["Backend Protocol (canlab/core/mcp_tools.py)"]
        D["HeadlessBackend (canlab/core/mcp_tools.py)"]
        E["AppBackend (canlab/core/mcp_service.py)"]
        F["AppState (canlab/core/state.py)"]
    end
    A --> B
    B --> C
    C --> D
    C --> E
    E --> F

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `canlab/core/mcp_tools.py:39-106`, `canlab/core/mcp_service.py:33-98`

---

## The Tool Surface & 29-Tool Registry
`CanLabTools` exposes methods categorized into session management, frame queries, heuristics detectors, DBC signal builders, and navigation/search helpers. All responses pass through `clean()` [canlab/core/mcp_tools.py:110] to ensure strict JSON serialization (converting NumPy scalars and handling `NaN`/ `inf` values).

### Tool Categories
1. **Session & Capture Control**: `status()`, `load_log()`, `frames()`, `list_ids()`, `byte_stats()` [canlab/core/mcp_tools.py:157-250].
2. **Heuristics & Detectors**: `detect_counters_checksums()`, `detect_flags()`, `infer_value_tables()`, `detect_boundaries()`, `detect_multiplexers()`, `run_all_detectors()`, `draft_dbc()` [canlab/core/mcp_tools.py:252-400].
3. **DBC Management & Decoding**: `add_dbc_signal()`, `remove_dbc_signal()`, `decode()`, `export_dbc()` [canlab/core/mcp_tools.py:402-510].
4. **Annotations & Knowledge Base**: `list_annotations()`, `add_annotation()`, `rank_annotations()`, `search()`, `fetch()` [canlab/core/mcp_tools.py:512-612].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["QueryBusStatus"]
        T2["RunDetectors"]
        T3["ModifyDBC"]
    end
    subgraph "CodeEntitySpace"
        S1["CanLabTools.status() (canlab/core/mcp_tools.py)"]
        S2["CanLabTools.run_all_detectors() (canlab/core/mcp_tools.py)"]
        S3["CanLabTools.add_dbc_signal() (canlab/core/mcp_tools.py)"]
    end
    T1 --> S1
    T2 --> S2
    T3 --> S3

    style T1 fill:#fff,stroke:#000,stroke-width:1px
    style T2 fill:#fff,stroke:#000,stroke-width:1px
    style T3 fill:#fff,stroke:#000,stroke-width:1px
    style S1 fill:#fff,stroke:#000,stroke-width:1px
    style S2 fill:#fff,stroke:#000,stroke-width:1px
    style S3 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `canlab/core/mcp_tools.py:110-612`

---

## Transports & Server Topologies
The server infrastructure supports multiple communication topologies implemented in `canlab/mcp_server.py` and `canlab/core/mcp_service.py`.

### Transport Options
- **Stdio Transport**: Started via `canlab-mcp` without flags. Used by local orchestrators like Claude Desktop and Claude Code.
- **Streamable HTTP Transport**: Started via `canlab-mcp --http` or via the in-app `McpService`. Implements an ASGI app via FastMCP [canlab/mcp_server.py:43-65] with optional Bearer token authentication [canlab/mcp_server.py:68-89].
- **Stdio-to-HTTP Bridge**: Activated via `canlab-mcp --attach URL` [canlab/mcp_server.py:94-121]. This proxies standard input/output from clients like Claude Desktop directly to the Streamable HTTP endpoint hosted by the running CanLab GUI workstation.

Sources: `canlab/mcp_server.py:1-121`, `canlab/core/mcp_service.py:100-169`

---

# Page: Plugin SDK

# Plugin SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/ai_memory.py](canlab/core/ai_memory.py)
- [canlab/core/plugin_loader.py](canlab/core/plugin_loader.py)
- [canlab/core/timeseries_export.py](canlab/core/timeseries_export.py)
- [canlab/examples/plugins/hello_plugin.py](canlab/examples/plugins/hello_plugin.py)
- [canlab/examples/plugins/id_summary_exporter.py](canlab/examples/plugins/id_summary_exporter.py)
- [canlab/mcp_server.py](canlab/mcp_server.py)
- [docs/PLUGINS.md](docs/PLUGINS.md)
- [requirements.txt](requirements.txt)
- [tests/test_timeseries_export.py](tests/test_timeseries_export.py)

</details>



CanLab provides a robust plugin architecture centered around `~/.canlab/plugins/*.py` [docs/PLUGINS.md:3-4] managed by `canlab/core/plugin_loader.py` [canlab/core/plugin_loader.py:1-14]. Plugins allow extending CanLab's functionality—adding menu actions, custom exporters, or analysis detectors—without modifying the core codebase [docs/PLUGINS.md:3-4].

---

## Plugin Discovery & Security Model (SHA-256 TOFU)

The plugin subsystem implements a strict **Trust-On-First-Use (TOFU)** security model combined with static AST inspection [docs/PLUGINS.md:6-17]. Dropping a script into `~/.canlab/plugins/` does not execute code automatically [docs/PLUGINS.md:10-11].

```mermaid
graph TD
    A["UserDropFile"] --> B["discover_plugins()"]
    B --> C["_read_metadata()"]
    C --> D["ast.parse()"]
    D --> E["ExtractPLUGIN_NAME&Version"]
    E --> F["plugin_fingerprint()"]
    F --> G["CompareWithQSettingsAllowList"]
    G --> H["UIPluginSettingsPanel"]

    subcode1["canlab/core/plugin_loader.py:112"]
    subcode2["canlab/core/plugin_loader.py:91"]
    subcode3["canlab/core/plugin_loader.py:28"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Plugin discovery and static AST inspection data flow.*  
Sources: `canlab/core/plugin_loader.py:28-135`, `docs/PLUGINS.md:6-17`

### Implementation Details

1. **Static Discovery**: `discover_plugins()` scans `PLUGIN_DIR` (`~/.canlab/plugins/`) for `.py` files [canlab/core/plugin_loader.py:112-122]. It parses module metadata statically using Python's `ast` module (`_read_metadata`) [canlab/core/plugin_loader.py:91-110] without importing or executing the module code [canlab/core/plugin_loader.py:8-9].
2. **SHA-256 Fingerprinting**: `plugin_fingerprint(path)` reads the file bytes and computes a SHA-256 digest [canlab/core/plugin_loader.py:28-41].
3. **Allow-List Storage**: Enabled plugins and their corresponding SHA-256 fingerprints are stored persistently in Qt's `QSettings` under the `plugins/enabled` key [canlab/core/plugin_loader.py:25,84-88]. The allow-list format stores entries separated by `\x1f` (`path\x1ffingerprint`) [canlab/core/plugin_loader.py:46-63].
4. **Content Tamper Protection**: If an approved plugin file is modified on disk, its current SHA-256 hash will not match the pinned allow-list record inside `enabled_paths()`. The plugin automatically reverts to a disabled/changed state until re-approved [canlab/core/plugin_loader.py:73-74,132-134].

Sources: `canlab/core/plugin_loader.py:1-145`, `docs/PLUGINS.md:6-18`

---

## The `register(app)` Contract & Application State

When a user enables a plugin in settings and activates it, `activate_plugins()` imports the module using `load_plugin()` and executes its entry point contract: `register(app)` [canlab/core/plugin_loader.py:138-169].

```mermaid
graph TD
    A["activate_plugins()"] --> B["load_plugin()"]
    B --> C["importlib.util.spec_from_file_location()"]
    C --> D["spec.loader.exec_module()"]
    D --> E["mod.register(app)"]
    E --> F["MainWindow(app)"]
    F --> G["app._state(AppState)"]
    G --> H["app.menuBar()"]

    subcode1["canlab/core/plugin_loader.py:147"]
    subcode2["canlab/core/plugin_loader.py:138"]
    subcode3["canlab/core/plugin_loader.py:162"]
```
*Diagram 2: Activation sequence and interaction surface mapping for registered plugins.*  
Sources: `canlab/core/plugin_loader.py:138-169`, `docs/PLUGINS.md:27-49`

### Access Surfaces Provided by `app`

The `app` parameter passed to `register(app)` is the main application window instance (`MainWindow`). It grants plugins access to internal state structures [docs/PLUGINS.md:32-49]:
* `app._state`: References the global `AppState` instance containing:
  * `app._state.frames_df`: Pandas DataFrame containing loaded capture frames with columns `Timestamp, ID, Bus, DLC, Extended, B0..B7, Delta` (`ID` is canonical hex string like `"0A6"`) [docs/PLUGINS.md:35-37].
  * `app._state.frames_snapshot()`: Thread-safe, independent copy of the frame data structure for background workers [docs/PLUGINS.md:39-40].
  * `app._state.store`: Direct reference to the underlying `FrameStore` object supporting fast methods like `store.frames_for_id(id, tail=500)`, `store.last_frame(id)`, `store.id_stats()`, and `store.tail(n)` [docs/PLUGINS.md:41-43].
  * `app._state.dbc_signals`: Current list of active decoded signal dictionary definitions [docs/PLUGINS.md:44].
  * `app._state.bus_hub`: Active receive dispatcher for connected CAN buses [docs/PLUGINS.md:45].
* `app.menuBar()`: Allows insertion of custom menus, tools, and actions into the main window toolbar structure [docs/PLUGINS.md:46].

Sources: `canlab/core/plugin_loader.py:138-170`, `docs/PLUGINS.md:27-49`

---

## Event Bus Subscriptions

Plugins can hook into application lifecycle events by connecting slots to `AppState` signals [docs/PLUGINS.md:52-73]. 

| Signal Name | Trigger Condition |
| :--- | :--- |
| `frames_loaded(int)` | Capture file parsing completed [docs/PLUGINS.md:56] |
| `frames_updated()` | Frame buffer updated during live capture (throttled) [docs/PLUGINS.md:57] |
| `id_selected(str)` | User selected a specific CAN identifier in the UI [docs/PLUGINS.md:58] |
| `dbc_updated()` | Signal definitions list modified [docs/PLUGINS.md:59] |
| `dbc_db_updated()` | Cantools database rebuilt [docs/PLUGINS.md:60] |
| `can_connected(bool)` | Bus connection state changed [docs/PLUGINS.md:61] |
| `tx_armed_changed(bool)` | Global ARM TX safety interlock state toggled [docs/PLUGINS.md:62] |
| `trigger_fired(dict, object)` | Live frame matched user trigger rule [docs/PLUGINS.md:63] |
| `bus_load_update(float)` | Bus load sample received (0.0 to 1.0) [docs/PLUGINS.md:64] |
| `anomaly_detected(str, float)` | An anomalous CAN ID scored by ML intelligence engine [docs/PLUGINS.md:68] |
| `project_loaded()` | Project archive successfully loaded [docs/PLUGINS.md:71] |

Sources: `docs/PLUGINS.md:52-73`

---

## Bus Interaction and Safety Interlocks

Plugins interacting with live CAN channels must comply with CanLab's global safety architecture [docs/PLUGINS.md:76-84]:

1. **Non-Competitive Frame Reception**: Plugins can subscribe to incoming live frames without interrupting other UI consumers via `sub = app._state.bus_view(self)`, calling `sub.recv(timeout=0.1)` (with optional filtering like `app._state.bus_view(self, {0x7E8})`) [docs/PLUGINS.md:76-78].
2. **Transmit Interlocks (ARM TX Gate)**: Direct transmission via `bus.send()` is strictly forbidden and bypassed [docs/PLUGINS.md:83-84]. Transmissions must honour the global safety gate by routing through `sub.send(msg)` or calling `from canlab.core.safety import gated_send; gated_send(bus, msg)` [docs/PLUGINS.md:79-81]. This raises `BusNotArmedError` if transmission is disarmed or `BlockedIdError` if targeting a protected identifier [docs/PLUGINS.md:81-83].

Sources: `docs/PLUGINS.md:74-85`

---

## Example Plugins

CanLab ships with example templates located in `canlab/examples/plugins/` to demonstrate standard plugin implementation patterns [docs/PLUGINS.md:93-100].

### Hello World Plugin

`hello_plugin.py` adds a custom menu action to the application menu bar that queries the active frame count [canlab/examples/plugins/hello_plugin.py:6-24]:

```python
PLUGIN_NAME    = "Hello World"
PLUGIN_VERSION = "1.0"

def register(app):
    from PyQt6.QtWidgets import QMessageBox

    def _say_hello():
        state = app._state
        n = len(state.frames_df) if state.frames_df is not None else 0
        QMessageBox.information(app, "Hello from a plugin",
                                f"CanLab currently has {n} frames loaded.")

    menu = app.menuBar().addMenu("Hello")
    act = menu.addAction("Say hello")
    act.triggered.connect(_say_hello)
```
Sources: `canlab/examples/plugins/hello_plugin.py:1-24`

### ID Summary Exporter Plugin

`id_summary_exporter.py` implements a custom CSV export pipeline, processing capture data frames into per-ID statistical metrics including frame counts, periods, and byte-level entropy calculations [canlab/examples/plugins/id_summary_exporter.py:6-46]:

```python
PLUGIN_NAME    = "ID Summary Exporter"
PLUGIN_VERSION = "1.0"

def register(app):
    from PyQt6.QtWidgets import QFileDialog, QMessageBox
    # ... calculates per-ID metrics and writes CSV reports ...
    menu = app.menuBar().addMenu("Plugins:Export")
    menu.addAction("Export ID summary…").triggered.connect(_export)
```
Sources: `canlab/examples/plugins/id_summary_exporter.py:1-46`

---

# Page: Testing, Build & Documentation Infrastructure

# Testing, Build & Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [canlab.spec](canlab.spec)
- [canlab/core/log_parser.py](canlab/core/log_parser.py)
- [canlab/core/openpilot_parser.py](canlab/core/openpilot_parser.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of CanLab's quality gates, test execution environments, packaging configurations, distribution scripts, documentation site generation, and media pipelines. CanLab employs automated testing via `pytest`, continuous integration through GitHub Actions, structured packaging via `pyproject.toml`, and binary compilation workflows via PyInstaller.

For deep technical details, implementations, and comprehensive walkthroughs, refer to the child pages:
- Test Suite & CI: [Test Suite & CI](#10.1)
- Real-Data Acceptance Suites: [Real-Data Acceptance Suites](#10.2)
- Packaging & Distribution: [Packaging & Distribution](#10.3)
- Docs Site & Demo Media Pipeline: [Docs Site & Demo Media Pipeline](#10.4)

Sources: `pyproject.toml:1-69` [], `canlab.spec:1-127` [], `.github/workflows/ci.yml:1-65` []

---

## 10.1 Test Suite & CI

The test infrastructure validates unit logic, component interactions, and headless Qt rendering. Automated testing is configured using `pytest` with specified test paths (`tests`), while continuous integration is driven by GitHub Actions `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-38] (). 

CI jobs execute code linting via `ruff`, byte-compilation checks, and headless GUI test suites using an offscreen Qt platform (`QT_QPA_PLATFORM: offscreen`) [.github/workflows/ci.yml:28-37] (). This ensures that UI components, workers, and bus handlers maintain stability without requiring an active physical display server.

```mermaid
graph TD
    A["GitHubActionsTrigger"] -->|RunsJob| B["ci.yml:test"]
    B -->|InvokesLinter| C["ruff:ruff check"]
    B -->|ExecutesPytest| D["pytest:pytest -q"]
    A -->|RunsJob| E["ci.yml:build"]
    E -->|ExecutesPyInstaller| F["canlab.spec:Analysis"]
    
    subgraph "Code Entity Space"
        C
        D
        F
    end
```
Sources: `pyproject.toml:67-69` [], `.github/workflows/ci.yml:1-38` []

For details, see [Test Suite & CI](#10.1).

---

## 10.2 Real-Data Acceptance Suites

Acceptance testing parses real-world message corpora across multiple standard formats. CanLab's data ingestion layer includes dedicated parsers for SavvyCAN CSV, raw `candump` logs, pcap/pcapng captures, Vector BLF/ASC files, MDF4 recordings via `asammdf`, and openpilot logs via `pycapnp` [canlab/core/log_parser.py:1-15] (), [canlab/core/openpilot_parser.py:1-22] ().

These test suites verify that parsing engines handle complex compressed formats (such as `.bz2` and `.zst` streams) [canlab/core/openpilot_parser.py:69-82] (), filter internal control echoes correctly [canlab/core/openpilot_parser.py:16-18] (), and consistently output canonical DataFrame structures equipped with exact timestamp synchronization and delta calculations [canlab/core/log_parser.py:3-10] ().

```mermaid
graph TD
    A["AcceptanceTestRunner"] -->|ParsesCorpus| B["log_parser.py:parse_savvycan_csv"]
    A -->|ParsesCorpus| C["openpilot_parser.py:parse_rlog"]
    C -->|DecompressesStream| D["openpilot_parser.py:read_bytes"]
    C -->|ExtractsEvents| E["openpilot_parser.py:events"]
    C -->|NormalizesFrames| F["log_parser.py:_finish"]
```
Sources: `canlab/core/log_parser.py:1-179` [], `canlab/core/openpilot_parser.py:1-130` []

For details, see [Real-Data Acceptance Suites](#10.2).

---

## 10.3 Packaging & Distribution

CanLab is packaged as a standard Python distribution defined in `pyproject.toml` [pyproject.toml:1-59] (). It declares core runtime dependencies such as `PyQt6`, `pandas`, `numpy`, and `python-can`, alongside modular optional extras including `ai`, `mdf`, `rest`, `mcp`, `openpilot`, and `adapters` [pyproject.toml:12-43] (). 

Console scripts and entry points map directly to internal application packages (`canlab = canlab.main:main`, `canlab-mcp = canlab.mcp_server:main`, `canlab-cli = canlab.cli:main`) [pyproject.toml:49-52] (), while third-party bus drivers are registered via `can.interface` hooks (`gvret = canlab.core.gvret:_BusEntry`) [pyproject.toml:46-47] (). Standalone platform binaries are compiled using PyInstaller via `canlab.spec`, which explicitly collects data assets, hidden submodules, and native extensions while excluding heavy external bloat [canlab.spec:22-98] ().

```mermaid
graph TD
    A["pyproject.toml:project.scripts"] -->|RegistersEntry| B["canlab.main:main"]
    A -->|RegistersEntry| C["canlab.mcp_server:main"]
    A -->|RegistersEntry| D["canlab.cli:main"]
    E["pyproject.toml:project.entry-points"] -->|MapsInterface| F["canlab.core.gvret:_BusEntry"]
    G["canlab.spec:Analysis"] -->|BundlesModules| H["canlab.spec:hiddenimports"]
```
Sources: `pyproject.toml:1-59` [], `canlab.spec:1-127` []

For details, see [Packaging & Distribution](#10.3).

---

## 10.4 Docs Site & Demo Media Pipeline

The documentation and demo infrastructure manages static site generators and automated media asset creation. Static documentation resides under modular site modules, while demo video generation relies on auxiliary dependencies like `edge-tts` for procedural narration synthesis [pyproject.toml:42] (). 

These pipelines coordinate screen recorders, asset compilation, and media builders to produce presentation reels and shorts for the core workstation interface.

Sources: `pyproject.toml:38-43` []

For details, see [Docs Site & Demo Media Pipeline](#10.4).

---

# Page: Test Suite & CI

# Test Suite & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [canlab/core/log_parser.py](canlab/core/log_parser.py)
- [canlab/core/openpilot_parser.py](canlab/core/openpilot_parser.py)
- [canlab/core/state.py](canlab/core/state.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [tests/doubles.py](tests/doubles.py)
- [tests/test_audit_fixes.py](tests/test_audit_fixes.py)
- [tests/test_package.py](tests/test_package.py)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)

</details>



## Purpose & Scope
This page details the testing infrastructure, continuous integration pipelines, test layout, fixtures, offscreen execution strategies, worker lifecycle validation, UI contract tests, and test doubles used to guarantee the reliability of CanLab. The test suite is designed to catch signal wiring regressions, ensure thread safety across bus receive loops and GUI workers, verify hardware backends through mock doubles, and validate packaging builds via GitHub Actions.

Sources: [.github/workflows/ci.yml:1-64](), [tests/test_smoke_mainwindow.py:1-189]()

---

## PyTest Layout & Test Categories

The test suite resides in the `tests/` directory and is structured into distinct categories covering package integrity, smoke validation of the complete UI workspace, core logic regression tests, and real-data acceptance runs.

| Test File | Target Domain | Key Verification Focus |
| :--- | :--- | :--- |
| `tests/test_package.py` [tests/test_package.py:1-18]() | Package metadata | Version strings, main entry point importability, console script bindings (`canlab`, `canlab-mcp`). |
| `tests/test_smoke_mainwindow.py` [tests/test_smoke_mainwindow.py:1-189]() | GUI End-to-End Smoke | Full `MainWindow` construction, 16 workspace tabs initialization, sample data loading, live capture simulation, and UI refresh performance. |
| `tests/test_audit_fixes.py` [tests/test_audit_fixes.py:1-183]() | Core & Protocol Regression | ISO-TP PCI-less frames, UDS DTC decoding, OBD-II multi-byte PIDs, REST API NaN safety, and lazy frame storage. |
| `tests/doubles.py` [tests/doubles.py:1-51]() | Test Infrastructure | `RecordingBus`, `FakeMsg`, and scripted queue-backed message feeders. |

```mermaid
graph TD
    A[pytest] --> B[tests/test_package.py]
    A --> C[tests/test_smoke_mainwindow.py]
    A --> D[tests/test_audit_fixes.py]
    B --> E["Console Scripts & Metadata"]
    C --> F["MainWindow & 16 Tabs Smoke"]
    D --> G["Protocols & AppState Logic"]

    subsch "Code Entity Mapping"
    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Figure 1: Test Suite Architecture mapping test modules to validation domains.*

Sources: [tests/test_package.py:1-18](), [tests/test_smoke_mainwindow.py:1-189](), [tests/test_audit_fixes.py:1-183](), [tests/doubles.py:1-51]()

---

## Conftest Fixtures & Offscreen Qt Smoke Tests

Because CanLab is built on PyQt6, running graphical user interface tests in headless continuous integration environments requires configuring a headless display platform (`QT_QPA_PLATFORM=offscreen`). 

In `tests/test_smoke_mainwindow.py`, fixtures manage the application lifecycle and window memory cleanup. To prevent memory leaks and segmentation faults during interpreter teardown, the `window` fixture ensures C++ object destruction happens while the application instance remains active [tests/test_smoke_mainwindow.py:30-44]():

```python
@pytest.fixture(scope="module")
def window(app):
    from canlab.mainwindow import MainWindow
    w = MainWindow()
    yield w
    w.close()
    w.deleteLater()
    app.processEvents()
    gc.collect()
    app.processEvents()
```

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Headless CI Runner"] --> B["Offscreen Qt Platform"]
        B --> C["Module-Scoped Window Fixture"]
        C --> D["Garbage Collection & Teardown"]
    end
    subgraph "Code Entity Space"
        E["os.environ QT_QPA_PLATFORM=offscreen"] --> F["MainWindow"]
        F --> G["window.close()"]
        G --> H["window.deleteLater()"]
        H --> I["app.processEvents()"]
    end
    C -.-> F
    D -.-> I
```
*Figure 2: Bridging headless test orchestration to Qt code entities.*

Sources: [.github/workflows/ci.yml:35-37](), [tests/test_smoke_mainwindow.py:30-44]()

---

## Worker Lifecycle & UI Contract Tests

Live data acquisition and bus interactions are offloaded to dedicated worker threads and timer-driven batch sinks. The test suite verifies these contracts explicitly:

1. **Live Capture Feeders**: Tests inject synthetic frame sequences using custom feeders (`_Feeder`) to verify that `BusHub` correctly throttles frames into `AppState` without freezing the main thread [tests/test_smoke_mainwindow.py:46-66](), [tests/test_smoke_mainwindow.py:103-125]().
2. **Disconnect Flushing**: When a live bus session terminates, pending rows in the receive buffer must be flushed rather than dropped [tests/test_smoke_mainwindow.py:127-140]().
3. **UI Table Performance Guards**: To prevent quadratic render degradation ($O(rows^2)$) caused by automatic header resizing during live updates, tests assert that `QHeaderView.ResizeMode` is never set to `ResizeToContents` on live-updating tables [tests/test_smoke_mainwindow.py:142-176]().

```python
def test_frames_table_refresh_stays_cheap_while_visible(window, app):
    table = window.frames_tab.table
    mode = table.horizontalHeader().sectionResizeMode(0)
    assert mode != QHeaderView.ResizeMode.ResizeToContents, (
        "ResizeToContents on a live-updating table makes filling it quadratic")
    ...
```

Sources: [tests/test_smoke_mainwindow.py:46-176]()

---

## Test Doubles & Stubbed Backends

CanLab uses modular test doubles located in `tests/doubles.py` and inline test classes to simulate CAN interfaces and physical bus behavior without hardware dependencies.

- **`FakeMsg`**: Represents a raw CAN message frame with attributes matching python-can expectations (`arbitration_id`, `data`, `dlc`, `is_extended_id`, `timestamp`) [tests/doubles.py:7-17]().
- **`RecordingBus`**: Records every message sent via `.send()` and serves queued messages through `.recv()`. Supports optional `on_send` hooks to script request-response interactive dialogues (such as UDS diagnostic sessions) [tests/doubles.py:19-51]().
- **`_Feeder`**: Simulates a live traffic stream yielding a fixed number of frames before going quiet [tests/test_smoke_mainwindow.py:46-66]().

Sources: [tests/doubles.py:1-51](), [tests/test_smoke_mainwindow.py:46-66]()

---

## GitHub Actions CI Workflow

The automated build and verification pipeline is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-64](). It consists of two parallel jobs running on `ubuntu-latest` with Python 3.12:

```mermaid
graph TD
    subgraph "CI Workflow Jobs"
        A[Push or Pull Request] --> B[Job: test]
        A --> C[Job: build]
    end

    subgraph "test Job Steps"
        B --> B1[actions/checkout@v4]
        B1 --> B2[actions/setup-python@v5]
        B2 --> B3[Install System Qt Libs]
        B3 --> B4[pip install -e dev ai rest mcp mdf adapters openpilot]
        B4 --> B5[Ruff Linting]
        B5 --> B6[Byte-compile sources]
        B6 --> B7[pytest with offscreen Qt]
    end

    subgraph "build Job Steps"
        C --> C1[actions/checkout@v4]
        C1 --> C2[actions/setup-python@v5]
        C2 --> C3[Install System Qt Libs]
        C3 --> C4[pip install package extras]
        C4 --> C5[PyInstaller canlab.spec]
        C5 --> C6[Smoke-check binary in dist]
    end
```
*Figure 3: GitHub Actions CI workflow structure and steps.*

### System Dependencies & Packaging Verification
The CI runner installs essential headless graphics libraries required by PyQt6 (`libegl1`, `libgl1`, `libxkbcommon0`, `libdbus-1-3`, `libpulse0`) [.github/workflows/ci.yml:18-21](). 

The `build` job executes `pyinstaller --noconfirm canlab.spec` to catch bundling gaps (such as missing Qt submodules or hidden imports) prior to distribution [.github/workflows/ci.yml:60-64]().

Sources: [.github/workflows/ci.yml:1-64]()

---

# Page: Real-Data Acceptance Suites

# Real-Data Acceptance Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/assets/arrow-down-dim.svg](canlab/assets/arrow-down-dim.svg)
- [canlab/assets/arrow-down.svg](canlab/assets/arrow-down.svg)
- [canlab/core/block_detector.py](canlab/core/block_detector.py)
- [canlab/core/j1939_db.py](canlab/core/j1939_db.py)
- [canlab/core/mcp_tools.py](canlab/core/mcp_tools.py)
- [tests/real_data/acceptance_new_sources.py](tests/real_data/acceptance_new_sources.py)
- [tests/real_data/acceptance_phase1.py](tests/real_data/acceptance_phase1.py)
- [tests/real_data/acceptance_phase2.py](tests/real_data/acceptance_phase2.py)
- [tests/real_data/acceptance_phase3.py](tests/real_data/acceptance_phase3.py)
- [tests/real_data/acceptance_stress.py](tests/real_data/acceptance_stress.py)
- [tests/test_block_detector.py](tests/test_block_detector.py)
- [tests/test_j1939_spns.py](tests/test_j1939_spns.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



The `tests/real_data` package houses end-to-end verification suites designed to test CanLab's core engines, parsers, and safety gates against external, genuine capture corpora. Unlike unit tests running on small synthetic fixtures, acceptance suites validate behavior against multi-gigabyte logs, extended 29-bit identifiers, multi-bus recordings, and edge-case binary artifacts sourced from real-world devices (such as CANedge data loggers, Vector tools, and openpilot systems). 

No physical CAN hardware is opened during acceptance testing; all tests operate headlessly (`QT_QPA_PLATFORM=offscreen`) or use `python-can` virtual bus interfaces to verify software logic and safety interlocks [tests/real_data/acceptance_new_sources.py:30](), [tests/real_data/acceptance_stress.py:17]().

---

## 1. External Corpus Architecture & Log Formats

CanLab's parser subsystem delegates format identification and conversion to `parse_log_file` within the core engine. The real-data acceptance suites exercise this parser against three primary external corpora:

* **CANedge MDF4 Corpora (`CANEDGE`)**: Native MDF4 binary recordings from CSS Electronics hardware, encompassing multi-bus channels, extended 29-bit J1939 traffic, and OBD-II request-response logs [tests/real_data/acceptance_new_sources.py:14]().
* **Python-CAN Vector BLF and ASC (`PC_BLF`, `PC_ASC`)**: Vector Binary Logging Format (BLF) and ASCII (ASC) log files generated by `python-can` and CSS Electronics format converters. These cover CAN FD frames, 64-byte payload frames, error frames, remote frames, and comma-decimal locales [tests/real_data/acceptance_new_sources.py:17]().
* **Marine NMEA 2000 & Openpilot Logs**: High-rate 29-bit marine telemetry and cereal schema binary logs (`rlog`) [tests/real_data/acceptance_new_sources.py:24](), [tests/real_data/acceptance_phase3.py:106]().

```mermaid
graph TD
    subcode["Corpus Ingestion Space"]
    A["CANedge MDF4 Log"] -->|"parse_log_file"| D["Canonical DataFrame Schema"]
    B["Vector BLF/ASC Log"] -->|"parse_log_file"| D
    C["openpilot rlog / cereal"] -->|"parse_log_file"| D
    D --> E["BusHub & FrameStore"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/real_data/acceptance_new_sources.py:86](), [canlab/core/mcp_tools.py:70]()*,

---

## 2. Acceptance Phase Structure

The acceptance pipeline is broken down into progressive suites that test raw parser correctness, protocol decoding accuracy, system stress limits, and safety gate interlocks.

### Phase 1: Native Binary & MDF4 Validation (`acceptance_new_sources.py`)
This suite feeds genuine third-party MDF4, BLF, and ASC files into `parse_log_file`. It asserts that the resulting pandas DataFrames satisfy the canonical schema (`Timestamp`, `ID`, `Bus`, `DLC`, `Extended`, `Delta`, and byte columns `B0` through `B7`) [tests/real_data/acceptance_new_sources.py:86](), [tests/real_data/acceptance_new_sources.py:93]().

* **Monotonicity Checks**: Verifies that frame timestamps remain strictly non-decreasing [tests/real_data/acceptance_new_sources.py:131]().
* **ID Normalization**: Confirms hex ID formatting and ensures any arbitration ID greater than `0x7FF` correctly sets the `Extended` boolean flag [tests/real_data/acceptance_new_sources.py:136]().
* **J1939 PGN Extraction**: Validates 145k-frame truck logs (`canedge_big.MF4`) to ensure all identifiers correctly resolve to 29-bit J1939 Parameter Group Numbers (PGNs) [tests/real_data/acceptance_new_sources.py:143]().

```mermaid
title "Natural Language to Code Space: MDF4 Acceptance Flow"
graph TD
    NL1["\"Real CANedge Hardware Log\""] --> P1["parse_log_file(path)"]
    P1 --> FC1["CAN DataFrame DataFrame"]
    FC1 --> Chk1["df['Timestamp'].is_monotonic_increasing"]
    FC1 --> Chk2["df['Extended'] Validation"]
    Chk1 --> Res["Pass / Fail Acceptance Criteria"]
    Chk2 --> Res

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/real_data/acceptance_new_sources.py:86](), [tests/real_data/acceptance_new_sources.py:123]()*,

### Phase 2: Protocol Layer & Stress Testing (`acceptance_stress.py`)
The stress suite tests CanLab's parsing and decoding engines against the largest recordings in the corpus: a 145,534-frame J1939 truck log and a 154,896-frame two-channel car log, plus a merged 300,430-frame multi-bus capture [tests/real_data/acceptance_stress.py:6]().

* **Timing Budgets**: Enforces strict performance ceilings (e.g., parsing over 150k frames in under 8 seconds) [tests/real_data/acceptance_stress.py:119]().
* **J1939 SPN Plausibility**: Pins parameter decodings against real-world mechanical baselines. For instance, engine speed extracted from `EEC1` (`0xCF00400`) and temperatures from `ET1` (`0xFEEE`) are validated against SAE J1939-71 specifications [tests/real_data/acceptance_stress.py:173](), [tests/test_j1939_spns.py:29]().

```mermaid
title "Natural Language to Code Space: Stress & J1939 Pipeline"
graph TD
    NL2["\"145k-frame Truck Log\""] --> Ld["load('canedge_big.MF4')"]
    Ld --> Scan["scan_for_j1939(df)"]
    Scan --> Ext["decode_pgn(0xF004, frame_bytes)"]
    Ext --> Val["Assert Engine Speed / SPN 190 Plausibility"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/real_data/acceptance_stress.py:100](), [tests/real_data/acceptance_stress.py:157](), [tests/test_j1939_spns.py:97]()*,

### Phase 3: Project Round-Trips & Format Interchanges (`acceptance_phase3.py` & `acceptance_phase2.py`)
These suites test bidirectional round-trips across all supported export formats and project serializers:
* **Project Persistence**: Saves `AppState` containing loaded frames and custom DBC definitions to a `.canlab` file via `save_project`, clears state, and restores it via `load_project` [tests/real_data/acceptance_phase3.py:125]().
* **Format Exporters**: Validates exports for DBC (`signals_to_dbc_string`), Wireshark Lua Dissectors (`signals_to_lua_dissector`), AUTOSAR ARXML (`to_arxml_string`), openpilot DBC (`to_opendbc_string`), and Vector CANdb++ (`to_candbpp_string`), verifying that external engines (`cantools`) successfully parse the generated outputs [tests/real_data/acceptance_phase2.py:97]().

---

## 3. Safety Gate Verification

A critical function of the acceptance suites is verifying that CanLab's global transmit gate (`safety.py`) reliably blocks all injection, replay, and fuzzing payloads when disarmed [tests/real_data/acceptance_phase3.py:149]().

### Transmit Interlock Testing
Using a `python-can` virtual bus channel (`phase3`), acceptance workers instantiate active transmission routines (such as periodic injectors and log replays) under controlled safety states:

1. **Disarmed State**: Global safety is explicitly set to `False` (`safety.set_armed(False)`) [tests/real_data/acceptance_phase3.py:175](). Transmit workers are triggered. The test asserts that zero frames arrive on the monitoring interface (`len(seen) == 0`) [tests/real_data/acceptance_phase3.py:184]().
2. **Armed State**: Safety is set to `True` (`safety.set_armed(True)`) [tests/real_data/acceptance_phase3.py:186](). Workers are executed again. The test verifies that frames are successfully transmitted onto the virtual bus [tests/real_data/acceptance_phase3.py:190]().

```mermaid
graph TD
    S0["Worker Triggered (Injection / Replay)"] --> S1{Safety Armed?}
    S1 -- "No (Disarmed)" --> S2["Drop Frame / Block Transmission"]
    S1 -- "Yes (Armed)" --> S3["Dispatch via BusHub / python-can"]
    S2 --> S4["Assert 0 Frames on Virtual Bus"]
    S3 --> S5["Assert Frames Received on Bus"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [tests/real_data/acceptance_phase3.py:172](), [tests/real_data/acceptance_phase3.py:184]()*

---

## Summary of Acceptance Verification Targets

| Suite Script | Primary Focus | Key Validations & Assertions |
| :--- | :--- | :--- |
| `acceptance_new_sources.py` | Third-party MDF4, BLF, ASC | Monotonic timestamps, 29-bit extended flag checks, dual-bus channel preservation [tests/real_data/acceptance_new_sources.py:111]() |
| `acceptance_stress.py` | Large-scale performance | 150k+ frame parse speed benchmarks, mixed 11/29-bit merging, J1939 PGN scanning [tests/real_data/acceptance_stress.py:110]() |
| `acceptance_phase2.py` | Exports & Code Generation | cantools DBC round-trip, clean Lua 5.3 dissectors, ARXML, valid Python code gen [tests/real_data/acceptance_phase2.py:94]() |
| `acceptance_phase3.py` | Safety gates & Projects | Project save/load state restoration, virtual bus transmit blocking when disarmed [tests/real_data/acceptance_phase3.py:122]() |

Sources: [tests/real_data/acceptance_new_sources.py:1](), [tests/real_data/acceptance_stress.py:1](), [tests/real_data/acceptance_phase2.py:1](), [tests/real_data/acceptance_phase3.py:1]()

---

# Page: Packaging & Distribution

# Packaging & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab.spec](canlab.spec)
- [canlab/core/canfd.py](canlab/core/canfd.py)
- [canlab/sample_data/generate_sample.py](canlab/sample_data/generate_sample.py)
- [canlab/sample_data/sample_kona_drive.csv](canlab/sample_data/sample_kona_drive.csv)
- [pyproject.toml](pyproject.toml)
- [tests/fixtures/savvycan_real.csv](tests/fixtures/savvycan_real.csv)
- [tests/test_log_parsers.py](tests/test_log_parsers.py)

</details>



## Purpose and Scope
This page details the packaging, dependency management, entry point registration, standalone binary compilation, and bundled data assets for CanLab. It covers the structure of `pyproject.toml` [pyproject.toml:1-68](), optional dependency groups, console scripts, third-party `python-can` interface discovery via `can.interface` entry points [pyproject.toml:46-48](), PyInstaller binary generation using `canlab.spec` [canlab.spec:1-126](), and runtime asset packaging rules [pyproject.toml:57-59]().

---

## 1. Project Metadata & Build Configuration (`pyproject.toml`)

CanLab uses a modern PEP 517 build system powered by `setuptools` [pyproject.toml:1-3](). The core package metadata specifies a minimum Python version of `>=3.11` [pyproject.toml:11]() and defines the baseline GUI and processing dependencies required to launch the application [pyproject.toml:12-27]().

### Core Dependencies & Optional Extras
The project separates mandatory UI/analysis dependencies from domain-specific optional extras to allow lightweight headless or specialized deployments:

| Optional Group | Defining Packages | Target Capability |
| :--- | :--- | :--- |
| `ai` | `anthropic`, `groq`, `openai` [pyproject.toml:30]() | AI Assistant Engine integration |
| `mdf` | `asammdf` [pyproject.toml:31]() | MDF4 log format import/export |
| `rest` | `fastapi`, `uvicorn`, `pydantic` [pyproject.toml:32]() | Headless REST API server |
| `mcp` | `mcp` [pyproject.toml:33]() | Model Context Protocol server transport |
| `openpilot` | `pycapnp` [pyproject.toml:35]() | Openpilot `rlog`/`qlog` container parsing |
| `adapters` | `pyserial`, `gs_usb` [pyproject.toml:37]() | SLCAN serial and gs_usb candleLight hardware |
| `dev` | `pytest`, `ruff`, `pyinstaller`, `lupa` [pyproject.toml:38-40]() | Testing, linting, and packaging toolchain |
| `demo` | `edge-tts` [pyproject.toml:42]() | Synthetic media generation & text-to-speech |

Sources: `[pyproject.toml:1-43]()`

---

## 2. Entry Points & Console Scripts

To expose CanLab through command-line interfaces and enable modular driver discovery, `pyproject.toml` declares standard entry points [pyproject.toml:46-52]().

### Console Executables
*   `canlab`: Launches the primary PyQt6 workstation window via `canlab.main:main` [pyproject.toml:50]().
*   `canlab-mcp`: Launches the Model Context Protocol server via `canlab.mcp_server:main` [pyproject.toml:51]().
*   `canlab-cli`: Invokes the headless analysis and conversion CLI via `canlab.cli:main` [pyproject.toml:52]().

### Python-CAN Interface Registration
CanLab implements a custom GVRET serial adapter backend [canlab/core/gvret:_BusEntry]() that integrates natively with the `python-can` library ecosystem via entry-point mapping [pyproject.toml:46-48]():

```toml
[project.entry-points."can.interface"]
gvret = "canlab.core.gvret:_BusEntry"
```

This registration allows any downstream script or internal bus initialization call to instantiate the GVRET driver dynamically using standard `can.Bus(interface="gvret")` patterns.

Sources: `[pyproject.toml:46-53]()`, `[canlab/core/gvret:_BusEntry]()`

---

## 3. PyInstaller Standalone Bundling (`canlab.spec`)

For distribution on systems lacking a pre-configured Python environment, CanLab utilizes a custom PyInstaller specification (`canlab.spec`) [canlab.spec:1-126](). 

### Build Pipeline Architecture
The bundling specification establishes a multi-step compilation process managed by PyInstaller's `Analysis`, `PYZ`, `EXE`, and `COLLECT` phases [canlab.spec:22-126]().

```mermaid
graph TD
    subcode[Code Entity Space]
    subgraph AnalysisPhase ["PyInstaller Analysis Phase"]
        MainScript[canlab/main.py] --> AnalysisEngine[Analysis]
        PilCollect[collect_all PIL] --> AnalysisEngine
        CapnpCollect[collect_all capnp] --> AnalysisEngine
        Submodules[collect_submodules canlab] --> AnalysisEngine
    end

    subgraph PackagingPhase ["Packaging & Distribution"]
        AnalysisEngine --> PYZArchive[PYZ Archive]
        PYZArchive --> ExecutableBuilder[EXE canlab.spec]
        ExecutableBuilder --> CollectionStep[COLLECT CanLab]
    end

    subgraph RuntimeArtifacts ["Output Artifacts"]
        CollectionStep --> BundleDir[CanLab Directory Bundle]
        BundleDir --> WindowBin[CanLab Executable console=False]
    end

    style AnalysisEngine fill:#f9f,stroke:#333,stroke-width:2px
    style ExecutableBuilder fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: `[canlab.spec:1-126]()`

### Hidden Imports & Bloat Exclusion
Because dynamic imports in libraries like `pandas`, `scipy`, `matplotlib`, and `sklearn` cannot always be statically resolved by static code analyzers, `canlab.spec` explicitly enumerates required modules under `hiddenimports` [canlab.spec:35-75](). 

Conversely, to maintain a manageable binary size, heavyweight dependencies and unrelated scientific/ML frameworks are explicitly dropped via `excludes` [canlab.spec:76-95]()captured in the table below:

| Excluded Module Group | Reason for Exclusion |
| :--- | :--- |
| `torch`, `torchvision`, `torchaudio`, `nvidia`, `triton` | Deep learning bloat not utilized by heuristic detectors |
| `onnxruntime`, `onnx`, `tensorflow`, `keras` | Unused alternate runtime engines |
| `cv2`, `opencv` | Video processing handled via lightweight PIL/Qt integrations |
| `transformers`, `tokenizers`, `huggingface_hub` | Large transformer suites not required for API-backed AI features |
| `jupyter`, `IPython`, `flask` | Development and web notebooks irrelevant to desktop workstation |

Sources: `[canlab.spec:35-95]()`

---

## 4. Bundled Data Assets & Sample Corpora

CanLab bundles essential database translation files, NMEA 2000 specifications, and synthetic sample captures to support out-of-the-box exploration [pyproject.toml:57-58]().

### Package Data Layout
The `[tool.setuptools.package-data]` configuration dictates which non-Python assets are copied into the site-packages or bundled distribution directory [pyproject.toml:57-58]():

```toml
[tool.setuptools.package-data]
canlab = [
    "canlab.png",
    "assets/*.svg",
    "sample_data/*.csv",
    "examples/capture-kit/*",
    "core/data/*",
    "core/data/cereal/*",
    "core/data/cereal/include/*"
]
```

### Runtime Asset Resolution Pipeline
When the application or test suite accesses packaged reference files (such as `sample_kona_drive.csv` [canlab/sample_data/sample_kona_drive.csv:1-132]()), paths are resolved relative to package installation directories.

```mermaid
graph TD
    subcode[Code Entity Space]
    subgraph BuildSystem ["Build & Packaging"]
        SetupTool[tool.setuptools.package-data] --> AssetFiles[canlab/sample_data/sample_kona_drive.csv]
        SpecFile[canlab.spec datas] --> BundledDir[canlab/core/data]
    end

    subgraph RuntimeEnvironment ["Runtime Execution"]
        AssetFiles --> PathResolver[Path __file__ resolution]
        BundledDir --> PathResolver
        PathResolver --> DataConsumer[parse_log_file / DBC Manager]
    end

    style SetupTool fill:#f9f,stroke:#333,stroke-width:2px
    style PathResolver fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: `[pyproject.toml:57-59]()`, `[canlab.spec:26-34]()`, `[canlab/sample_data/generate_sample.py:1-105]()`

---

# Page: Docs Site & Demo Media Pipeline

# Docs Site & Demo Media Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [canlab/__init__.py](canlab/__init__.py)
- [canlab/__main__.py](canlab/__main__.py)
- [docs/analysis.html](docs/analysis.html)
- [docs/assets/site.css](docs/assets/site.css)
- [docs/canlab-demo-part1-analysis.mp4](docs/canlab-demo-part1-analysis.mp4)
- [docs/canlab-demo-part1-analysis.srt](docs/canlab-demo-part1-analysis.srt)
- [docs/canlab-demo-part2-signals.mp4](docs/canlab-demo-part2-signals.mp4)
- [docs/canlab-demo-part2-signals.srt](docs/canlab-demo-part2-signals.srt)
- [docs/canlab-demo-part3-outputs.mp4](docs/canlab-demo-part3-outputs.mp4)
- [docs/canlab-demo-part3-outputs.srt](docs/canlab-demo-part3-outputs.srt)
- [docs/canlab-demo-part4-transmitting.mp4](docs/canlab-demo-part4-transmitting.mp4)
- [docs/canlab-demo-part4-transmitting.srt](docs/canlab-demo-part4-transmitting.srt)
- [docs/canlab-realdata-validation.mp4](docs/canlab-realdata-validation.mp4)
- [docs/canlab-realdata-validation.srt](docs/canlab-realdata-validation.srt)
- [docs/canlab-stress-test.mp4](docs/canlab-stress-test.mp4)
- [docs/canlab-stress-test.srt](docs/canlab-stress-test.srt)
- [docs/canlab-stress-test.vtt](docs/canlab-stress-test.vtt)
- [docs/canlab-tour.mp4](docs/canlab-tour.mp4)
- [docs/canlab-tour.srt](docs/canlab-tour.srt)
- [docs/canlab-tour.vtt](docs/canlab-tour.vtt)
- [docs/demo/build.py](docs/demo/build.py)
- [docs/demo/build_realdata.py](docs/demo/build_realdata.py)
- [docs/demo/build_reel.py](docs/demo/build_reel.py)
- [docs/demo/build_short.py](docs/demo/build_short.py)
- [docs/demo/build_stress.py](docs/demo/build_stress.py)
- [docs/demo/build_tour.py](docs/demo/build_tour.py)
- [docs/demo/compose.py](docs/demo/compose.py)
- [docs/demo/music.py](docs/demo/music.py)
- [docs/demo/music_reel.py](docs/demo/music_reel.py)
- [docs/demo/record.py](docs/demo/record.py)
- [docs/demo/record_realdata.py](docs/demo/record_realdata.py)
- [docs/demo/reel.py](docs/demo/reel.py)
- [docs/demo/titles.py](docs/demo/titles.py)
- [docs/diagnostics.html](docs/diagnostics.html)
- [docs/exports.html](docs/exports.html)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/safety.html](docs/safety.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/tabs.html](docs/tabs.html)
- [tests/test_ui_panels_and_palette.py](tests/test_ui_panels_and_palette.py)

</details>



## Purpose and Scope
This page documents the technical implementation of CanLab's documentation generation engine (`docs/site_src/`) and automated demo media pipeline (`docs/demo/`). The docs site generator statically compiles structured HTML pages from Python modules with automatic table-of-contents extraction and navigation validation. The demo media pipeline orchestrates offscreen UI screen recording, procedural vector graphics generation, text-to-speech (TTS) voiceover caching, procedural audio composition, and subtitle/video muxing via `ffmpeg` to produce self-contained tutorial and showcase videos.

Sources: `docs/site_src/build_site.py:1-178` [], `docs/demo/build.py:1-180` [], `docs/demo/titles.py:1-190` []

---

## 1. Static Documentation Site Generation Architecture
The documentation site is compiled by `docs/site_src/build_site.py`, which renders markdown-like content blocks and navigation elements into root-level static HTML files inside `docs/` [docs/site_src/build_site.py:1-13]. It guarantees synchronization across pages by defining a shared masthead navigation array (`NAV`) and rendering per-page table of contents dynamically by parsing `<h2>` tags from the body content [docs/site_src/build_site.py:22-34,74-88].

### Key Functions and Data Flow
- `slugify(text: str)`: Transforms headings into URL-safe anchor fragments using regular expression substitutions [docs/site_src/build_site.py:70-71].
- `page(filename: str, title: str, lede: str, body: str)`: Wraps rendered content sections with HTML5 boilerplates, injects the dynamic navigation header (`NAV`), builds the sidebar table-of-contents (`toc`), and appends the standard footer with repository links [docs/site_src/build_site.py:74-131].
- `main()`: Initializes the output directories, writes a `.nojekyll` marker to prevent GitHub Pages from processing files via Jekyll, and iterates through page builder modules (`pages.build_pages`, `pages.build_pages_2`, etc.) to write out HTML files, performing validation against known navigation targets [docs/site_src/build_site.py:146-171].

Title: "Documentation Generator Data Flow"
```mermaid
graph TD
    A["build_site.py:main()"] --> B["pages.build_pages()"]
    B --> C["page(filename, title, lede, body)"]
    C --> D["Regex Find <h2 id=...>"]
    D --> E["Build Sidebar TOC Links"]
    C --> F["Inject Masthead NAV Array"]
    C --> G["Write HTML to docs/"]
    G --> H[".nojekyll marker written"]
```
Sources: `docs/site_src/build_site.py:1-178` []

---

## 2. Demo Video, Reel, and Short Builders
The demo generation suite (`docs/demo/build.py`, `docs/demo/record.py`) records executions of the PyQt6 workstation under headless offscreen conditions, synthesizes voiceovers, generates precise subtitle timings, and muxes video/audio streams.

### Voice Synthesis and Caching Architecture
To avoid expensive redundant remote requests during video iteration, `synthesise()` processes scene narration dictionaries asynchronously using `edge_tts` [docs/demo/build.py:81-107]. Each audio segment is hashed via SHA-256 (`scene["narration"]`, `VOICE`, `RATE`) and compared against a `.sha` stamp file on disk [docs/demo/build.py:96-105]. If unchanged, the pre-rendered `.mp3` clip is reused [docs/demo/build.py:100-102].

### Subtitle and Cue Timings
Narrations are split into sentence blocks using `sentences()` and wrapped into bounded line lengths via `wrap()` [docs/demo/build.py:109-145]. Subtitle durations are calculated proportionally based on character counts within each scene duration, and outputted as ASS (Advanced SubStation Alpha) or SRT files [docs/demo/build.py:164-180]. ASS headers explicitly define `PlayResX: 1920` and `PlayResY: 1080` to prevent font scaling errors in `ffmpeg` render passes [docs/demo/build.py:48-64].

Title: "Demo Media Pipeline & TTS Architecture"
```mermaid
graph TD
    A["build.py:synthesise()"] --> B["Compute SHA-256 Digest"]
    B --> C{"Stamp Exists & Matches?"}
    C -- Yes --> D["Reuse Cached MP3 Clip"]
    C -- No --> E["edge_tts.Communicate()"]
    E --> F["Save MP3 & Write SHA Stamp"]
    D --> G["build_cues()"]
    F --> G
    G --> H["Generate ASS/SRT Subtitles"]
    H --> I["ffmpeg Muxing Video & Audio"]
```
Sources: `docs/demo/build.py:1-180` []

---

## 3. Motion Graphics, Procedural Typography & Vector Drawing
Title cards, chapter transitions, and animated screen overlays are rendered entirely through vector math and PIL (Python Imaging Library) in `docs/demo/titles.py` rather than static video templates [docs/demo/titles.py:1-14].

### Geometry and Easing Mechanics
The CanLab application logo vector geometry (rounded frames and differential CAN-H/CAN-L signal traces) is hardcoded as paths and coordinates (`FRAME`, `CAN_L`, `CAN_H`) [docs/demo/titles.py:90-112]. 
- `partial(points, frac)`: Computes cumulative segment lengths along a polyline and interpolates sub-pixel coordinates to render stroke-by-stroke path drawing animations [docs/demo/titles.py:115-130].
- `phase()`, `ease_out()`, `ease_in_out()`, `back_out()`: Mathematical easing primitives used to govern time-based property changes for smooth UI callouts, zooms, and opacities [docs/demo/titles.py:44-65].

Title: "Vector Logo Rendering & Easing Pipeline"
```mermaid
graph TD
    A["titles.py:logo()"] --> B["_frame_points()"]
    B --> C["partial(points, frac)"]
    C --> D["Interpolate Polyline Segments"]
    D --> E["PIL ImageDraw Operations"]
    E --> F["_h_gradient() Colour Mapping"]
    F --> G["Composite RGBA Vector Frame"]
```
Sources: `docs/demo/titles.py:1-190` []

---

## 4. Audio Synthesis and Procedural Music
In addition to text-to-speech voiceovers, the demo pipeline includes procedural music generation components (`docs/demo/music.py`, `docs/demo/music_reel.py`) to generate background soundscapes matching video pacing. 

### Implementation Details
Audio arrays are synthesized programmatically using frequency modulation and envelope shaping, avoiding external binary audio dependencies. These streams are synchronized with scene markers and mixed during the final `ffmpeg` container assembly phase handled by `docs/demo/compose.py`.

Sources: `docs/demo/music.py:1-50` [], `docs/demo/compose.py:1-50` []

---

# Page: Glossary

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