<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_manager.cc](src/core/dbc/dbc_manager.cc)
- [src/core/dbc/dbc_manager.h](src/core/dbc/dbc_manager.h)
- [src/core/streams/abstract_stream.cc](src/core/streams/abstract_stream.cc)
- [src/core/streams/abstract_stream.h](src/core/streams/abstract_stream.h)
- [src/core/streams/message_state.cc](src/core/streams/message_state.cc)
- [src/core/streams/message_state.h](src/core/streams/message_state.h)
- [src/modules/system/stream_manager.h](src/modules/system/stream_manager.h)
- [src/modules/system/system_relay.cc](src/modules/system/system_relay.cc)
- [src/modules/system/system_relay.h](src/modules/system/system_relay.h)
- [src/tools/routeinfo.cc](src/tools/routeinfo.cc)

</details>



Cabana's architecture is built upon a reactive pipeline that transforms raw CAN data into structured, human-readable information. The system is divided into three primary layers: the **Stream Abstraction** (data ingestion and analysis), the **DBC Data Model** (structural definitions), and the **Global Management** layer (singletons that coordinate state across the application).

### System Overview

The following diagram illustrates the relationship between the core entities and how data flows from a source into the UI-ready snapshots.

```mermaid
graph TD
    subgraph "Data Ingestion (Producer Thread)"
        A["AbstractStream"] -- "processNewMessage()" --> B["MessageState"]
        B -- "update()" --> C["DataPattern Analysis"]
    end

    subgraph "Global Coordination (Singletons)"
        D["StreamManager"] -- "holds" --> A
        E["dbc::Manager"] -- "provides masks to" --> B
        F["QUndoStack"] -- "modifies" --> E
    end

    subgraph "UI Presentation (Main Thread)"
        G["MessageSnapshot"] -- "derived from" --> B
        H["MainWindow"] -- "observes" --> D
        I["MessageModel"] -- "observes" --> A
    end

    A -- "commitSnapshots()" --> G
    E -- "DBCFileChanged()" --> A
```
**Sources:** [src/core/streams/abstract_stream.h:35-138](), [src/modules/system/stream_manager.h:10-56](), [src/core/dbc/dbc_manager.h:17-68]()

---

### Stream Abstraction and CAN Event Pipeline

The stream layer abstracts the source of CAN data—whether it is a live SocketCAN interface, a Panda hardware device, or a recorded openpilot route.

*   **`AbstractStream`**: The base class for all data sources. It manages a `MonotonicBuffer` for memory-efficient `CanEvent` storage and coordinates the threading model between data producers and the UI consumer. [src/core/streams/abstract_stream.h:35-138]()
*   **`MessageState`**: Maintains the "hot" state of a specific CAN ID, including frequency calculation, bit-flip counters, and temporal masks. [src/core/streams/message_state.h:18-61]()
*   **Analysis Engine**: Inside `MessageState::update`, the system performs real-time pattern detection, classifying bytes as `Increasing`, `Decreasing`, `Toggle`, or `RandomlyNoisy`. [src/core/streams/message_state.cc:38-77]()

For details, see [Stream Abstraction and CAN Event Pipeline](#2.1).

**Sources:** [src/core/streams/abstract_stream.cc:19-30](), [src/core/streams/message_state.cc:104-132]()

---

### DBC Data Model

The DBC layer provides the "schema" for the raw CAN data. It defines how bits are grouped into signals and how those signals are scaled into physical values.

*   **`dbc::Manager`**: A global singleton (accessed via `GetDBC()`) that manages multiple `dbc::File` instances and maps them to specific CAN buses (sources). [src/core/dbc/dbc_manager.h:70-70]()
*   **Signal Definitions**: Handles complex layouts including big/little endianness, signed/unsigned values, and multiplexing (where signal definitions change based on a "multiplexor" bit).
*   **Masking**: The DBC manager provides bitmasks to the stream layer so that known signals can be filtered out during reverse-engineering sessions. [src/core/dbc/dbc_manager.cc:69-95]()

For details, see [DBC Data Model](#2.2).

**Sources:** [src/core/dbc/dbc_manager.h:17-68](), [src/core/dbc/dbc_manager.cc:156-161]()

---

### Global Singletons and Wiring

The application state is wired together using several key singletons and coordination patterns:

| Singleton | Class | Responsibility |
| :--- | :--- | :--- |
| `StreamManager` | `StreamManager` | Owns the active `AbstractStream`. Forwards stream signals (seeking, paused, updated) to the rest of the app. |
| `DBC Manager` | `dbc::Manager` | Central registry for all loaded DBC files and their bus assignments. |
| `Undo Stack` | `QUndoStack` | (Internal to MainWindow) Tracks all DBC modifications to provide robust Undo/Redo capabilities. |
| `System Relay` | `SystemRelay` | Handles global logging, download progress, and system-level event propagation. |

#### Code Entity Mapping

This diagram shows how specific code entities interact to fulfill a "Seek" request, bridging the gap between a user action and the internal state.

```mermaid
sequenceDiagram
    participant UI as "TimelineSlider"
    participant SM as "StreamManager::instance()"
    participant AS as "AbstractStream (ReplayStream)"
    participant MS as "MessageState"

    UI->>SM: emit seeking(seconds)
    SM->>AS: seekTo(seconds)
    Note over AS: Producer thread stops
    AS->>AS: updateSnapshotsTo(seconds)
    AS->>MS: init() with data at T=seconds
    AS->>SM: emit seekedTo(seconds)
    SM->>UI: Update UI elements
```

**Sources:** [src/modules/system/stream_manager.h:10-56](), [src/core/streams/abstract_stream.cc:111-170](), [src/modules/system/system_relay.h:5-15]()

---

### Undo/Redo Command System

All modifications to the DBC data model are encapsulated in command objects. This ensures that the `dbc::Manager` state remains consistent and that every change—from renaming a signal to changing a message size—can be reverted.

*   **Command Integration**: UI components do not call `dbc::Manager` directly for edits; instead, they push commands onto the global `QUndoStack`.
*   **Signal Propagation**: When a command executes, it calls the appropriate method on `dbc::Manager`, which then emits signals (e.g., `signalUpdated`, `maskUpdated`) that the `AbstractStream` and UI models observe. [src/core/dbc/dbc_manager.cc:69-85]()

For details, see [Undo/Redo Command System](#2.3).

**Sources:** [src/core/dbc/dbc_manager.h:51-59](), [src/core/streams/abstract_stream.cc:28-29]()

---

