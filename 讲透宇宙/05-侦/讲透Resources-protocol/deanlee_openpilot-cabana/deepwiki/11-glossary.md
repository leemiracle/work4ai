<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_signal.cc](src/core/dbc/dbc_signal.cc)
- [src/core/dbc/dbc_signal.h](src/core/dbc/dbc_signal.h)
- [src/core/streams/abstract_stream.cc](src/core/streams/abstract_stream.cc)
- [src/core/streams/abstract_stream.h](src/core/streams/abstract_stream.h)
- [src/core/streams/message_state.cc](src/core/streams/message_state.cc)
- [src/core/streams/message_state.h](src/core/streams/message_state.h)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/charts/chart.cc](src/modules/charts/chart.cc)
- [src/modules/charts/chart.h](src/modules/charts/chart.h)
- [src/modules/charts/components/chart_signal.cc](src/modules/charts/components/chart_signal.cc)
- [src/modules/charts/components/chart_signal.h](src/modules/charts/components/chart_signal.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)
- [src/modules/inspector/binary/binary_delegate.cc](src/modules/inspector/binary/binary_delegate.cc)
- [src/modules/inspector/binary/binary_delegate.h](src/modules/inspector/binary/binary_delegate.h)
- [src/modules/inspector/binary/binary_model.cc](src/modules/inspector/binary/binary_model.cc)
- [src/modules/inspector/binary/binary_model.h](src/modules/inspector/binary/binary_model.h)
- [src/modules/inspector/binary/binary_view.h](src/modules/inspector/binary/binary_view.h)
- [src/modules/inspector/history/history_model.cc](src/modules/inspector/history/history_model.cc)
- [src/modules/inspector/history/history_model.h](src/modules/inspector/history/history_model.h)
- [src/modules/inspector/history/message_history.cc](src/modules/inspector/history/message_history.cc)
- [src/modules/message_list/message_list.cc](src/modules/message_list/message_list.cc)
- [src/modules/message_list/message_model.cc](src/modules/message_list/message_model.cc)
- [src/modules/message_list/message_model.h](src/modules/message_list/message_model.h)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used within Cabana. It serves as a technical reference for onboarding engineers to understand how high-level CAN bus reverse-engineering concepts map to specific C++ classes and data structures.

## Core Data Concepts

### MessageId
A unique identifier for a CAN message, consisting of a `source` (bus ID) and an `address` (CAN ID).
*   **Implementation:** Defined as a struct used as a key in most maps throughout the system.
*   **Sources:** [src/core/streams/abstract_stream.h:15-25]()

### CanEvent
The fundamental unit of data in Cabana. It represents a single raw CAN frame captured at a specific point in time.
*   **Implementation:** A packed struct containing `mono_ns` (monotonic timestamp), `src`, `address`, and a flexible array member `dat` for the payload.
*   **Memory Management:** Allocated using `MonotonicBuffer` to ensure cache locality and fast sequential access.
*   **Sources:** [src/core/streams/abstract_stream.h:30-40](), [src/core/streams/abstract_stream.cc:189-197]()

### MessageState
The "live" internal state of a specific `MessageId`. It performs real-time analysis on incoming data, such as frequency calculation and bit-flip tracking.
*   **Implementation:** `class MessageState`. It maintains a `ByteAnalysis` array to track patterns like `Increasing` or `Toggle`.
*   **Data Flow:** `AbstractStream::processNewMessage` updates the `MessageState` for every incoming packet.
*   **Sources:** [src/core/streams/message_state.h:18-61](), [src/core/streams/message_state.cc:38-77]()

### MessageSnapshot
A thread-safe, read-only copy of a `MessageState` used by the UI thread for rendering.
*   **Implementation:** `class MessageSnapshot`. It is updated from `MessageState` during the `commitSnapshots` cycle.
*   **Sources:** [src/core/streams/message_state.h:63-82](), [src/core/streams/abstract_stream.cc:32-68]()

## Data Analysis Terms

### Bit-Flip Tracking
The process of counting how many times a specific bit has changed its value (0 to 1 or 1 to 0). This is used to generate heatmaps in the Binary View.
*   **Implementation:** Tracked in `MessageState::bit_flips` and visualized via `BinaryModel::updateState`.
*   **Sources:** [src/core/streams/message_state.cc:59-63](), [src/modules/inspector/binary/binary_model.cc:173-183]()

### DataPattern
An enumeration classifying the behavior of a byte over time based on its value history.
*   **Values:** `None`, `Increasing`, `Decreasing`, `Toggle`, `RandomlyNoisy`.
*   **Implementation:** Calculated in `MessageState::updateByteAnalysis` using an Exponential Moving Average (EMA) of change rates and trend streaks.
*   **Sources:** [src/core/streams/message_state.h:11-16](), [src/core/streams/message_state.cc:104-132]()

### Masking (DBC & Suppressed)
The logic used to ignore certain bits during analysis.
*   **DBC Mask:** Bits already defined in the DBC file.
*   **Suppressed Mask:** Bits manually "muted" by the user to filter out noise.
*   **Combined Mask:** The bitwise OR of both, stored in `MessageState::mask_`.
*   **Sources:** [src/core/streams/message_state.cc:99-102](), [src/core/streams/message_state.cc:143-160]()

## System Architecture

### Stream Abstraction
The interface for all data sources (Live ZMQ, SocketCAN, or Replay logs).
*   **Entity:** `AbstractStream`.
*   **Key Functions:** `processNewMessage` (ingest), `commitSnapshots` (sync to UI), and `seekTo` (temporal navigation).
*   **Sources:** [src/core/streams/abstract_stream.h:70-120](), [src/core/streams/abstract_stream.cc:19-30]()

### The Commit Cycle
The mechanism that synchronizes the background processing thread with the UI thread.

**Data Flow: Ingest to Render**
```mermaid
graph TD
    subgraph "Producer Thread (AbstractStream)"
        A["Raw CAN Data"] -->|processNewMessage| B["MessageState (Master)"]
        B --> C["Update Analysis/Freq"]
    end

    subgraph "UI Thread (Main)"
        D["QTimer (FPS)"] -->|commitSnapshots| E["Lock Mutex"]
        E --> F["Copy MessageState to MessageSnapshot"]
        F --> G["Unlock Mutex"]
        G --> H["Emit snapshotsUpdated()"]
        H --> I["MessageModel::onSnapshotsUpdated"]
        I --> J["View Refresh (Hex/Signals)"]
    end
    
    C -.->|dirty_ids| E
```
*   **Sources:** [src/core/streams/abstract_stream.cc:32-68](), [src/modules/message_list/message_model.cc:145-166]()

## UI Components & Entities

### MessageModel
The tabular data provider for the main message list.
*   **Implementation:** `class MessageModel` (inherits `QAbstractTableModel`).
*   **Responsibilities:** Filtering by bus/ID/name, sorting, and providing `MessageSnapshot` pointers to the `MessageDelegate`.
*   **Sources:** [src/modules/message_list/message_model.h:11-85](), [src/modules/message_list/message_model.cc:32-61]()

### BinaryModel
The logic behind the 8xN bit grid in the Message Inspector.
*   **Implementation:** `class BinaryModel`.
*   **Responsibilities:** Mapping `dbc::Signal` bit ranges to grid cells, calculating heatmap intensity, and determining signal borders.
*   **Sources:** [src/modules/inspector/binary/binary_model.h:20-87](), [src/modules/inspector/binary/binary_model.cc:66-88]()

### ChartSignal
A bridge between a DBC Signal and a QtCharts series.
*   **Implementation:** `struct ChartSignal`.
*   **Responsibilities:** Managing the `QXYSeries` and its associated data buffer for rendering.
*   **Sources:** [src/modules/charts/chart.h:15-25](), [src/modules/charts/chart.cc:102-114]()

## Mapping: Natural Language to Code Entities

The following diagram maps common engineering tasks to the primary classes responsible for them.

**Entity Map: Feature to Class**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        N1["'I want to change how the HEX looks'"]
        N2["'I want to add a new data source'"]
        N3["'I want to save my DBC edits'"]
        N4["'I want to filter the message list'"]
        N5["'I want to see message history'"]
    end

    subgraph "Code Entity (Class/File)"
        C1["MessageDelegate"]
        C2["AbstractStream"]
        C3["DbcController"]
        C4["MessageModel"]
        C5["MessageHistoryModel"]
    end

    N1 --- C1
    N2 --- C2
    N3 --- C3
    N4 --- C4
    N5 --- C5

    style C1 font-family:monospace
    style C2 font-family:monospace
    style C3 font-family:monospace
    style C4 font-family:monospace
    style C5 font-family:monospace
```
*   **Sources:** [src/modules/message_list/message_delegate.h](), [src/core/streams/abstract_stream.h](), [src/modules/dbc/dbc_controller.h](), [src/modules/message_list/message_model.h](), [src/modules/inspector/history/history_model.h]()

## Technical Terms Summary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DBC** | Database CAN; a file format defining how raw bytes map to physical signals. | [src/core/dbc/dbc_file.h]() |
| **Bus/Source** | The physical or virtual CAN network index (e.g., Bus 0, Bus 1). | [src/core/streams/abstract_stream.h:15]() |
| **Monotonic Time** | Nanoseconds since boot, used for all temporal logic in Cabana. | [src/core/streams/abstract_stream.cc:15-17]() |
| **LSB/MSB** | Least Significant Bit / Most Significant Bit; critical for signal bit-ordering. | [src/modules/inspector/binary/binary_model.cc:80-81]() |
| **EMA** | Exponential Moving Average; used for frequency and noise smoothing. | [src/core/streams/message_state.cc:10-15]() |
| **UndoStack** | Global `QUndoStack` managing all DBC modifications. | [src/mainwin.cc:120-136]() |

*   **Sources:** [src/core/streams/message_state.cc:10-15](), [src/modules/inspector/binary/binary_model.cc:80-81](), [src/mainwin.cc:120-136]()