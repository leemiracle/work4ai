<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 5 Message Inspector · fetched 2026-11-16 -->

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

