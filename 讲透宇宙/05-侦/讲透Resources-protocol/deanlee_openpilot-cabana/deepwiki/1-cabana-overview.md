<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 1 Cabana Overview · fetched 2026-11-16 -->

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

