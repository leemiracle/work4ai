<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 4 Message List Panel · fetched 2026-11-16 -->

# Message List Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/message_list/message_header.cc](src/modules/message_list/message_header.cc)
- [src/modules/message_list/message_header.h](src/modules/message_list/message_header.h)
- [src/modules/message_list/message_list.cc](src/modules/message_list/message_list.cc)
- [src/modules/message_list/message_list.h](src/modules/message_list/message_list.h)
- [src/modules/message_list/message_model.cc](src/modules/message_list/message_model.cc)
- [src/modules/message_list/message_model.h](src/modules/message_list/message_model.h)
- [src/modules/message_list/message_table.cc](src/modules/message_list/message_table.cc)
- [src/modules/message_list/message_table.h](src/modules/message_list/message_table.h)

</details>



The **Message List Panel** provides a high-level tabular view of all CAN messages detected in the current stream. It serves as the primary navigation interface for Cabana, allowing users to filter, sort, and select messages for deeper inspection in the [Message Inspector](#5).

The panel is implemented via the `MessageList` class [src/modules/message_list/message_list.h:15-15](), which orchestrates a Model-View-Delegate architecture to handle high-frequency CAN data updates without UI degradation.

### System Architecture

The following diagram illustrates the relationship between the UI components and the underlying data models.

**Message List Component Map**
```mermaid
graph TD
    subgraph "View Layer (MessageList)"
        ML["MessageList (QWidget)"] --> MT["MessageTable (QTreeView)"]
        ML --> MH["MessageHeader (QHeaderView)"]
        MT --> MD["MessageDelegate (QStyledItemDelegate)"]
    end

    subgraph "Data Layer"
        MM["MessageModel (QAbstractTableModel)"]
        SM["StreamManager"]
        DB["dbc::Manager"]
    end

    MT -- "displays" --> MM
    MH -- "sets filters on" --> MM
    MM -- "fetches snapshots" --> SM
    MM -- "queries definitions" --> DB
    MD -- "renders hex for" --> MM
```
Sources: [src/modules/message_list/message_list.cc:16-55](), [src/modules/message_list/message_model.h:11-11]()

### Core Components

The panel consists of several specialized classes working in concert:

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Main Container** | `MessageList` | Manages the toolbar, layout, and signal routing between the table and the rest of the app [src/modules/message_list/message_list.h:15-53](). |
| **Table View** | `MessageTable` | A optimized `QTreeView` subclass that disables expensive branch rendering and handles horizontal scrolling via Shift+Wheel [src/modules/message_table.cc:8-32](). |
| **Header** | `MessageHeader` | A custom header that embeds `DebouncedLineEdit` widgets for per-column filtering [src/modules/message_list/message_header.h:9-31](). |
| **Data Model** | `MessageModel` | Aggregates data from `StreamManager` and `dbc::Manager`, handling sorting and filtering logic [src/modules/message_list/message_model.h:11-85](). |
| **Renderer** | `MessageDelegate` | Performs custom painting of the hex data column with byte-level colorization [src/modules/message_list/message_list.cc:23-23](). |

Sources: [src/modules/message_list/message_list.cc:16-24](), [src/modules/message_list/message_table.cc:8-18](), [src/modules/message_list/message_header.cc:42-52]()

### Filtering and Interaction

The `MessageHeader` provides an integrated filtering UI. It maps user input to the `MessageModel` to reduce the visible message set [src/modules/message_list/message_header.cc:20-31]().

*   **Text Filtering:** Applied to Name, Node, and ID columns.
*   **Range Filtering:** Numeric columns (Bus, ID, Freq, Count) support range syntax (e.g., `10-20`, `10-`, `-20`) [src/modules/message_list/message_model.cc:101-124]().
*   **Hex Filtering:** The Data column allows filtering by specific hex byte patterns.

The toolbar provides global bit suppression controls:
*   **Mute Active:** Silences currently changing bits to isolate new transitions [src/modules/message_list/message_list.cc:65-68]().
*   **Mute Defined:** Hides bit activity for bits already assigned to a signal in the DBC [src/modules/message_list/message_list.cc:79-81]().

### Data Flow and Update Cycle

The panel responds to `StreamManager::snapshotsUpdated` to refresh live data [src/modules/message_list/message_list.cc:103-103]().

**Message Update Pipeline**
```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant MM as MessageModel
    participant MT as MessageTable
    participant MD as MessageDelegate

    SM->>MM: snapshotsUpdated(ids, rebuild_required)
    alt structure changed
        MM->>MM: rebuild()
        MM->>MT: modelReset()
    else partial update
        MM->>MM: update Item::is_active
        MM->>MT: dataChanged(FREQ to DATA)
    end
    MT->>MD: paint(painter, index)
    MD->>MT: renders hex pixmap
```
Sources: [src/modules/message_list/message_model.cc:145-166](), [src/modules/message_list/message_list.cc:103-103]()

---

## Sub-Pages

### [MessageModel: Data Aggregation and Filtering](#4.1)
Deep dive into `MessageModel` (`QAbstractTableModel`): rebuild lifecycle, partial update optimization, DBC placeholder integration, filtering engine (text/numeric ranges), sorting, and inactive message visibility.

### [MessageDelegate: Hex Rendering and Colorization](#4.2)
Explains `MessageDelegate`'s custom painting pipeline: hex pixmap cache (256×3 states), byte-level ARGB colorization, 8-byte grouping gaps, `sizeForBytes` calculation, HiDPI support, and the `DataRef` structure bridging `MessageModel` and `MessageHistoryModel`.

---

