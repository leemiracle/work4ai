<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 6 Charts Panel · fetched 2026-11-16 -->

# Charts Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/charts_panel.cc](src/modules/charts/charts_panel.cc)
- [src/modules/charts/charts_panel.h](src/modules/charts/charts_panel.h)
- [src/modules/charts/components/charts_container.cc](src/modules/charts/components/charts_container.cc)
- [src/modules/charts/components/charts_container.h](src/modules/charts/components/charts_container.h)
- [src/modules/charts/components/charts_scroll_area.cc](src/modules/charts/components/charts_scroll_area.cc)
- [src/modules/charts/components/charts_scroll_area.h](src/modules/charts/components/charts_scroll_area.h)
- [src/modules/charts/components/charts_tab_manager.cc](src/modules/charts/components/charts_tab_manager.cc)
- [src/modules/charts/components/charts_tab_manager.h](src/modules/charts/components/charts_tab_manager.h)
- [src/modules/charts/signal_picker.cc](src/modules/charts/signal_picker.cc)
- [src/modules/charts/signal_picker.h](src/modules/charts/signal_picker.h)

</details>



The **Charts Panel** is the primary telemetry visualization system in Cabana. It provides a multi-chart, tabbed interface for plotting CAN signal values over time, synchronized with the global playback timeline. It supports complex layouts, signal merging, and interactive data exploration through zooming and scrubbing.

### Overview of Components

The system is orchestrated by the `ChartsPanel` class, which manages the lifecycle of charts and coordinates their alignment and synchronization.

| Component | Class | Responsibility |
|:---|:---|:---|
| **Main Panel** | `ChartsPanel` | Top-level coordinator for toolbars, tabs, and the scrollable chart area [src/modules/charts/charts_panel.h:19-90](). |
| **Tab Manager** | `ChartsTabManager` | Handles multiple views of charts, allowing users to organize signals into logical groups [src/modules/charts/components/charts_tab_manager.h:10-33](). |
| **Chart Container** | `ChartsContainer` | A grid-based layout engine that manages chart positioning and drag-and-drop interactions [src/modules/charts/components/charts_container.h:11-41](). |
| **Signal Picker** | `SignalPicker` | A dialog for batch-selecting signals from the DBC to add to the panel [src/modules/charts/signal_picker.h:11-38](). |
| **Scroll Area** | `ChartsScrollArea` | Provides a viewport for the charts with specialized auto-scroll behavior during drag operations [src/modules/charts/components/charts_scroll_area.h:6-24](). |

### System Architecture

The following diagram illustrates how the `ChartsPanel` integrates various sub-components to provide a unified visualization experience.

**Charts Panel Component Relationship**
```mermaid
graph TD
    subgraph "ChartsPanel [src/modules/charts/charts_panel.cc]"
        TP["ChartsToolBar"]
        TM["ChartsTabManager"]
        SA["ChartsScrollArea"]
        subgraph "ChartsContainer [src/modules/charts/components/charts_container.cc]"
            GL["QGridLayout"]
            CV1["ChartView 1"]
            CV2["ChartView 2"]
        end
    end

    SM["StreamManager"] -- "signals: snapshotsUpdated, seeking" --> ChartsPanel
    TP -- "signals: rangeChanged, new_plot_btn" --> ChartsPanel
    TM -- "signals: currentTabChanged" --> ChartsPanel
    SA -- "contains" --> ChartsContainer
    GL -- "manages" --> CV1
    GL -- "manages" --> CV2
```
Sources: [src/modules/charts/charts_panel.cc:13-47](), [src/modules/charts/components/charts_container.cc:20-27](), [src/modules/charts/components/charts_tab_manager.cc:5-20]()

### Key Features

#### Tabbed Multi-Chart Layout
The `ChartsTabManager` maintains associations between tabs and lists of `ChartView` objects [src/modules/charts/components/charts_tab_manager.h:21](). While the `ChartsPanel` owns the chart instances, the tab manager controls which charts are currently visible in the `ChartsContainer` [src/modules/charts/components/charts_tab_manager.cc:69-74]().

#### Signal Selection and Management
Users can add signals to the panel individually or via the `SignalPicker` dialog. The `SignalPicker` allows searching for messages and selecting multiple signals to be plotted simultaneously [src/modules/charts/signal_picker.cc:14-57]().
*   **Merge/Split**: Charts can be merged by dragging one `ChartView` onto another. The `ChartsPanel::mergeCharts` logic handles moving `ChartSignal` objects between views [src/modules/charts/charts_panel.h:25]().
*   **Serialization**: The entire chart layout, including signals and tab associations, can be serialized to a `QStringList` for session persistence [src/modules/charts/charts_panel.cc:29-30]().

#### Global Hover and Synchronization
The panel maintains a "global cursor" that synchronizes the hover state across all visible charts.
1.  When the mouse moves over a chart, `updateHoverFromCursor` calculates the corresponding timestamp [src/modules/charts/charts_panel.cc:133-152]().
2.  The `showCursor(time)` signal is emitted, and every `ChartView` is instructed to render its local cursor at that time [src/modules/charts/charts_panel.cc:101-123]().
3.  This ensures that values across different signals can be compared at the exact same millisecond.

#### Drag-and-Drop Interaction
The `ChartsContainer` implements complex drag-and-drop logic to allow reordering and merging.

**Drag-and-Drop State Machine**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Dragging : "dragEnterEvent (MIME: CHART_MIME_TYPE)"
    Dragging --> HoveringChart : "handleDragInteraction"
    HoveringChart --> InsertBefore : "rel_y < 0.2"
    HoveringChart --> Merge : "0.2 <= rel_y <= 0.8"
    HoveringChart --> InsertAfter : "rel_y > 0.8"
    InsertBefore --> Dropped : "dropEvent"
    Merge --> Dropped : "dropEvent"
    InsertAfter --> Dropped : "dropEvent"
    Dropped --> Idle : "emit chartDropped"
    Dragging --> Idle : "dragLeaveEvent"
```
Sources: [src/modules/charts/components/charts_container.cc:77-133]()

### Child Pages

For deeper technical details on the rendering engine and supporting UI components, refer to the following child pages:

*   **[Chart and ChartSignal: Rendering Engine](#6.1)**: Detailed documentation on the `QChart` subclass, OpenGL-accelerated series rendering, dynamic Y-axis scaling, and the `SeriesBounds` segment-tree for fast range queries.
*   **[Sparklines and Tooltips](#6.2)**: Documentation on the `Sparkline` component for inline signal previews and the `TipLabel` system used for cross-chart value display.

Sources: [src/modules/charts/charts_panel.cc:1-100](), [src/modules/charts/charts_panel.h:1-90](), [src/modules/charts/components/charts_container.cc:1-205](), [src/modules/charts/components/charts_tab_manager.cc:1-83](), [src/modules/charts/signal_picker.cc:1-119](), [src/modules/charts/components/charts_scroll_area.cc:1-62]()

---

