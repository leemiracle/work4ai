<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · page 6 Development Tools · fetched 2026-11-19 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/system/camerad/webcam/README.md](openpilot/system/camerad/webcam/README.md)
- [openpilot/tools/cabana/SConscript](openpilot/tools/cabana/SConscript)
- [openpilot/tools/cabana/streams/abstractstream.h](openpilot/tools/cabana/streams/abstractstream.h)
- [openpilot/tools/cabana/streams/devicestream.cc](openpilot/tools/cabana/streams/devicestream.cc)
- [openpilot/tools/cabana/streams/devicestream.h](openpilot/tools/cabana/streams/devicestream.h)
- [openpilot/tools/cabana/streams/replaystream.cc](openpilot/tools/cabana/streams/replaystream.cc)
- [openpilot/tools/cabana/utils/util.cc](openpilot/tools/cabana/utils/util.cc)
- [openpilot/tools/cabana/utils/util.h](openpilot/tools/cabana/utils/util.h)
- [openpilot/tools/plotjuggler/README.md](openpilot/tools/plotjuggler/README.md)
- [tools/CTF.md](tools/CTF.md)
- [tools/README.md](tools/README.md)
- [tools/scripts/get_fingerprint.py](tools/scripts/get_fingerprint.py)

</details>



## Purpose and Scope

This document provides an overview of the development and debugging tools available in openpilot. These tools enable developers to analyze CAN bus data, debug system behavior, validate changes, and iterate on implementations efficiently. For detailed information about testing frameworks and CI/CD infrastructure, see [Development and Testing](#5).

## Overview

The openpilot development toolchain consists of interactive GUI applications for data analysis, specialized command-line utilities for system introspection, and a unified environment setup process. The ecosystem is designed to support both native development on Ubuntu 24.04/macOS and remote debugging on comma hardware [tools/README.md:3-12]().

| Category | Primary Tools | Purpose |
|----------|--------------|---------|
| **Interactive Analysis** | Cabana | CAN bus analysis, DBC editing, and signal visualization [tools/README.md:57]() |
| **Log Replay & Libraries** | Replay, `tools/lib` | High-fidelity re-running of recorded drives and log file parsing [tools/README.md:60-62]() |
| **Visualization** | JotPluggler / PlotJuggler | Time-series telemetry plotting and synchronized visualization [tools/README.md:61-62]() |
| **Vehicle & ECU Tools** | `fw_versions.py`, `get_fingerprint.py` | Firmware version fingerprinting and ECU configuration [tools/scripts/get_fingerprint.py:3-11]() |
| **Device Access & Misc** | `ssh.py`, `adb_ssh.sh`, joysticks | Remote device access, scripting, and auxiliary debugging utilities [tools/README.md:58-60]() |

Sources: [tools/README.md:1-64](), [openpilot/tools/cabana/SConscript:1-64](), [tools/scripts/get_fingerprint.py:1-31]()

## Development Tool Architecture

The following diagram illustrates how various data sources interface with the primary development tools through unified log and route abstractions.

Title: Tooling Data Flow and Code Entities
```mermaid
graph TB
    subgraph "Data Sources"
        LiveDevice["Live Device<br/>msgq/zmq"]
        PandaHW["Panda Hardware<br/>USB/SPI"]
        LogFiles["Log Files<br/>rlog/qlog"]
        SocketCAN["SocketCAN<br/>Linux CAN"]
    end
    
    subgraph "Cabana - Interactive CAN Analysis"
        MainWindow["MainWindow<br/>tools/cabana/mainwin.cc"]
        
        subgraph "Stream Abstractions"
            DeviceStream["DeviceStream<br/>tools/cabana/streams/devicestream.cc"]
            PandaStream["PandaStream<br/>tools/cabana/streams/pandastream.cc"]
            ReplayStream["ReplayStream<br/>tools/cabana/streams/replaystream.cc"]
            SocketCanStream["SocketCanStream<br/>tools/cabana/streams/socketcanstream.cc"]
            AbstractStream["AbstractStream<br/>tools/cabana/streams/abstractstream.h"]
        end
        
        DeviceStream --> AbstractStream
        PandaStream --> AbstractStream
        ReplayStream --> AbstractStream
        SocketCanStream --> AbstractStream
        
        AbstractStream --> MainWindow
    end
    
    subgraph "Plotting and Replay"
        ReplayLib["Replay Tool<br/>tools/replay/replay.cc"]
        PlotJuggler["PlotJuggler / JotPluggler<br/>tools/plotjuggler/README.md"]
    end
    
    LogFiles --> ReplayLib
    ReplayLib --> PlotJuggler
    LiveDevice --> DeviceStream
    PandaHW --> PandaStream
    SocketCAN --> SocketCanStream
```

Sources: [openpilot/tools/cabana/SConscript:38-43](), [openpilot/tools/cabana/streams/abstractstream.h:23-113](), [tools/README.md:54-64]()

## Sub-Topics and Child Pages

### 6.1 Cabana CAN Analysis Tool
Cabana is an interactive CAN analyzer and DBC editor built with ImGui and C++ [tools/README.md:57](). It provides application shells, docking workspaces, settings management, and multiple stream sources (`ReplayStream`, `DeviceStream`, `PandaStream`, `SocketCanStream`) [openpilot/tools/cabana/SConscript:38-43]().
- For details, see [Cabana CAN Analysis Tool](#6.1).

Sources: [openpilot/tools/cabana/SConscript:38-43](), [tools/README.md:57]()

### 6.2 Replay and Log Libraries
The replay ecosystem encompasses segment managers, route and log readers (`LogReader`), frame readers (`FrameReader`), downloaders, and file management utilities under `tools/lib` [tools/README.md:60-62]().
- For details, see [Replay and Log Libraries](#6.2).

Sources: [tools/README.md:60-62]()

### 6.3 JotPluggler and PlotJuggler Visualization
Visualization tools include JotPluggler (an ImGui-based time-series plotter with custom series and DBC event extractors) and PlotJuggler plugins tailored for openpilot telemetry logs [tools/README.md:61]().
- For details, see [JotPluggler and PlotJuggler Visualization](#6.3).

Sources: [tools/README.md:61](), [openpilot/tools/plotjuggler/README.md:1-10]()

### 6.4 Vehicle Fingerprinting and ECU Tools
Tools for vehicle identification, ISO-TP parallel queries, VIN reading, and per-brand fingerprint databases under `tools/scripts/car` and `tools/scripts/get_fingerprint.py` [tools/scripts/get_fingerprint.py:1-31]().
- For details, see [Vehicle Fingerprinting and ECU Tools](#6.4).

Sources: [tools/scripts/get_fingerprint.py:1-31]()

### 6.5 Device Access and Misc Scripts
Utilities for SSH/ADB access helpers (`ssh.py`, `setup_ssh_keys.py`, `adb_ssh.sh`), joystick control, general maintenance scripts (`waste.py`, `retry.sh`), and profiling helpers [tools/README.md:58-60]().
- For details, see [Device Access and Misc Scripts](#6.5).

Sources: [tools/README.md:58-60]()

---

