<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 3 Main Window and Application Shell · fetched 2026-11-16 -->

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

