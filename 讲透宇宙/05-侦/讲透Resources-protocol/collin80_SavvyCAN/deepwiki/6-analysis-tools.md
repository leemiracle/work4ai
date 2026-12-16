<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 6 Analysis Tools · fetched 2026-11-16 -->

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canfilter.cpp](canfilter.cpp)
- [frameplaybackobject.cpp](frameplaybackobject.cpp)
- [frameplaybackobject.h](frameplaybackobject.h)
- [frameplaybackwindow.cpp](frameplaybackwindow.cpp)
- [frameplaybackwindow.h](frameplaybackwindow.h)
- [re/flowviewwindow.cpp](re/flowviewwindow.cpp)
- [re/flowviewwindow.h](re/flowviewwindow.h)
- [re/frameinfowindow.cpp](re/frameinfowindow.cpp)
- [re/frameinfowindow.h](re/frameinfowindow.h)
- [re/graphingwindow.cpp](re/graphingwindow.cpp)
- [re/graphingwindow.h](re/graphingwindow.h)
- [re/newgraphdialog.cpp](re/newgraphdialog.cpp)
- [re/newgraphdialog.h](re/newgraphdialog.h)
- [ui/dbcsignaleditor.ui](ui/dbcsignaleditor.ui)
- [ui/flowviewwindow.ui](ui/flowviewwindow.ui)
- [ui/frameinfowindow.ui](ui/frameinfowindow.ui)
- [ui/newgraphdialog.ui](ui/newgraphdialog.ui)

</details>



SavvyCAN provides several specialized windows for analyzing CAN bus data from different perspectives. These analysis tools help users understand CAN traffic patterns, message content, timing characteristics, and data relationships. This document explains the purpose and functionality of the primary analysis tools in SavvyCAN.

For information about sending frames on the CAN bus, see [Frame Sending](#7.1).

## Overview of Analysis Tools

SavvyCAN includes four main analysis tools:

```mermaid
graph TB
    CANData["CAN Data\n(CANFrameModel)"]
    
    CANData --> GraphingWindow["Graphing Window\nVisualize signal values over time"]
    CANData --> FrameInfoWindow["Frame Info Window\nDetailed statistics & data patterns"]
    CANData --> FlowViewWindow["Flow View Window\nByte/bit changes over time"]
    CANData --> FramePlaybackWindow["Frame Playback\nReplay captured frames"]
    
    GraphingWindow --> |"Uses"| DBCHandler["DBC Handler\nSignal definitions"]
    FrameInfoWindow --> |"Uses"| DBCHandler
    
    GraphingWindow --> |"Cross reference"| FrameInfoWindow
    FlowViewWindow --> |"Cross reference"| GraphingWindow

    style CANData stroke-width:2px
```

Sources: [graphingwindow.cpp:1-100](). [frameinfowindow.cpp:1-50](). [flowviewwindow.cpp:1-50](). [frameplaybackwindow.cpp:1-50]().

## Graphing Window

The Graphing Window plots signal values extracted from CAN frames over time, allowing users to visualize how values change during a capture session.

### Key Features

- Create multiple customizable graphs from CAN data
- Extract and plot specific bit fields from CAN messages
- Support for DBC signal definitions for named signals
- Real-time updating as new frames arrive
- Save/load graph definitions for reuse
- Export graph images and data to spreadsheets
- Interactive zooming, panning, and selection

```mermaid
graph TD
    subgraph "Graphing Window Architecture"
        UI["UI Components\n(QCustomPlot)"]
        GraphParams["Graph Parameters\n- ID\n- Start bit/length\n- Scaling\n- Formatting"]
        GraphLogic["Graph Logic\n- Extract values\n- Apply scaling\n- Plot data"]
        DataAccess["Data Access\n- Frame filtering\n- Value extraction"]
    end
    
    DBCFile["DBC Files\n(Signal definitions)"] --> GraphParams
    CANFrames["CAN Frames\n(From capture)"] --> DataAccess
    GraphParams --> GraphLogic
    DataAccess --> GraphLogic
    GraphLogic --> UI
    
    UI -- "User interaction" --> GraphParams
```

Sources: [graphingwindow.cpp:50-500](). [graphingwindow.h:14-47](). [newgraphdialog.cpp:1-50]().

### Graph Parameters

Each graph in the Graphing Window is defined by a set of parameters that control what data is extracted and how it's displayed:

| Parameter | Description |
| --- | --- |
| ID | CAN ID to extract data from |
| Start Bit | First bit position to extract |
| Bit Length | Number of bits to extract |
| Byte Order | Intel (little-endian) or Motorola (big-endian) |
| Signed | Whether to interpret value as signed or unsigned |
| Scale | Multiply extracted value by this factor |
| Bias | Add this value after scaling |
| Stride | Process only every nth frame |
| Bus | Which CAN bus to listen on (-1 for all) |
| DBC Signal | Optional association with a DBC signal |

Sources: [graphingwindow.h:14-47](). [newgraphdialog.cpp:190-315]().

### Creating Graphs

Graphs can be created manually by specifying extraction parameters or by selecting DBC signals:

1. Manual creation:
   - Specify CAN ID and bit positions to extract
   - Define scaling and formatting options
   - Set visual properties (line color, thickness, point style)

2. DBC-based creation:
   - Select node, message, and signal from DBC definitions
   - Parameters are automatically populated from signal properties
   - Association with DBC signal is maintained for reference

Sources: [newgraphdialog.cpp:93-275](). [graphingwindow.cpp:602-984]().

## Frame Information Window

The Frame Information Window provides detailed statistical analysis of CAN frames with a specific ID, showing patterns and characteristics of the data.

### Key Features

- Per-byte statistics (min/max values, histograms)
- Bit usage visualization showing which bits change
- Timing analysis (intervals between frames)
- Heat maps showing data patterns
- Graphs of byte values over time
- DBC signal statistics when available
- Exportable analysis results

```mermaid
flowchart TD
    FrameList["ID List\nSelectable CAN IDs"] --> |"Select ID"| Analysis["Analysis Engine"]
    Analysis --> Stats["Statistics\n- Min/max values\n- Timing info\n- Signal patterns"]
    Analysis --> Heatmap["Data Heatmap\nBit change frequency"]
    Analysis --> BitHisto["Bit Histogram\nBit usage patterns"]
    Analysis --> ByteGraphs["Byte Graphs\nValue over time"]
    Analysis --> TimeHisto["Timing Histogram\nFrame intervals"]
    
    CANFrames["CAN Frame Cache"] --> Analysis
    DBCHandler["DBC Handler"] --> Analysis
```

Sources: [frameinfowindow.cpp:231-400](). [frameinfowindow.cpp:402-650]().

### Statistical Analysis

For each selected CAN ID, the Frame Info Window calculates:

- Data length patterns
- Minimum and maximum values for each byte
- Bit field usage patterns
- Inter-frame timing statistics:
  - Average interval
  - Minimum and standard deviation
  - 5th and 95th percentiles

When DBC signals are defined for an ID, additional statistics show value distributions for interpreted signals.

Sources: [frameinfowindow.cpp:486-684]().

### Visualizations

The Frame Info Window provides several visualization tools:

1. **Byte Graphs**: Plot each data byte's value over time
2. **Bit Histogram**: Shows how frequently each bit position is set to 1
3. **Heatmap**: Visual representation of data byte patterns
4. **Timing Histogram**: Distribution of inter-frame intervals

These visualizations help identify patterns, cyclic data, and anomalies in the CAN traffic.

Sources: [frameinfowindow.cpp:38-104](). [frameinfowindow.cpp:132-167]().

## Flow View Window

The Flow View Window provides a dynamic view of how data changes over time for a specific CAN ID, with features to track bit-level changes.

### Key Features

- Live view of current and reference data bytes
- Graphing of byte values over time
- Playback controls to step through frame sequence
- Bit change tracking with trigger options
- Synchronized view with other analysis windows

```mermaid
stateDiagram-v2
    [*] --> SelectID: Choose CAN ID
    SelectID --> ViewData: Display current data
    
    ViewData --> PlayForward: Playback
    ViewData --> PlayBackward: Reverse playback
    PlayForward --> ViewData: Pause
    PlayBackward --> ViewData: Pause
    
    ViewData --> StepForward: Step by step
    ViewData --> StepBackward: Step by step
    StepForward --> ViewData
    StepBackward --> ViewData
    
    ViewData --> SetTrigger: Set bit triggers
    SetTrigger --> ViewData: Watch for changes
```

Sources: [flowviewwindow.cpp:12-150](). [flowviewwindow.cpp:152-250]().

### Reference-Based Analysis

A key feature of the Flow View is comparing current frame data against a reference:

1. The reference frame can be set manually or updated automatically
2. Changed bytes/bits are highlighted for easy identification
3. Specific bit changes can be watched by setting triggers
4. The system can track when certain bit values occur

This approach makes it easy to spot changes in otherwise complex data streams.

Sources: [flowviewwindow.cpp:277-350](). [flowviewwindow.cpp:425-500]().

### Graphing Capabilities

The Flow View includes graphing capabilities that show:

- Value of each data byte over time or frame count
- Visual indicators of byte changes
- Customizable graph appearance with selectable visible bytes

These graphs help understand the timing and relationship between byte changes in a frame.

Sources: [flowviewwindow.cpp:543-607](). [flowviewwindow.cpp:40-90]().

## Frame Playback Window

The Frame Playback Window allows replaying captured CAN frames back onto the bus or stepping through them for analysis purposes.

### Key Features

- Play frames forward or backward at adjustable speeds
- Step through frames one by one
- Filter which frame IDs are played back
- Loop playback sequences
- Create sequences from multiple sources (files, live capture)
- Optionally use original frame timing
- Send frames to selected CAN bus

```mermaid
graph TD
    subgraph "Sequence Management"
        SeqList["Sequence List\nFiles & Captures"]
        IDFilter["ID Filters\nSelect which IDs to use"]
        Timing["Timing Options\nSpeed & original timing"]
    end
    
    subgraph "Playback Control"
        PlayFwd["Play Forward"]
        PlayRev["Play Reverse"]
        Step["Step by Step"]
        Pause["Pause"]
        Stop["Stop"]
    end
    
    subgraph "Sequence Execution"
        PlaybackObject["Playback Object\nFrame processing"]
        CANOut["CAN Output\nSend to bus"]
    end
    
    SeqList --> PlaybackObject
    IDFilter --> PlaybackObject
    Timing --> PlaybackObject
    
    PlayFwd --> PlaybackObject
    PlayRev --> PlaybackObject
    Step --> PlaybackObject
    Pause --> PlaybackObject
    Stop --> PlaybackObject
    
    PlaybackObject --> CANOut
```

Sources: [frameplaybackwindow.cpp:15-80](). [frameplaybackwindow.h:13-73](). [frameplaybackobject.cpp:1-50]().

### Sequence Management

Frame Playback uses sequences of CAN frames that can come from multiple sources:

- Loaded from capture files
- Imported from the current live capture
- Organized into ordered playback lists
- Each sequence can have its own ID filters and loop count

This approach allows creating complex test scenarios by combining frames from different sources.

Sources: [frameplaybackwindow.cpp:513-574](). [frameplaybackobject.h:12-20]().

### Playback Threading

The playback functionality runs in a separate thread for better performance:

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant PO as "Playback Object Thread"
    participant CM as "CAN Connection Manager"
    
    UI->>PO: Initialize playback
    UI->>PO: Set sequence data
    UI->>PO: Start playback
    
    loop While playing
        PO->>PO: Process next frame
        PO->>CM: Send frame to bus
        PO->>UI: Update status
    end
    
    PO->>UI: Notify sequence end
    UI->>PO: Stop playback
```

This threading model ensures smooth playback even at high frame rates and prevents GUI freezing during playback operations.

Sources: [frameplaybackobject.cpp:121-184](). [frameplaybackobject.cpp:185-291]().

## Integration with Other Components

The analysis tools are integrated with the core SavvyCAN architecture and work together to provide a comprehensive analysis ecosystem.

### Shared Data Sources

All analysis tools access the same frame data through the central CANFrameModel:

```mermaid
graph TD
    CANFrameModel["CANFrameModel\nCentral frame storage"]
    
    CANFrameModel --> GraphingWindow
    CANFrameModel --> FrameInfoWindow
    CANFrameModel --> FlowViewWindow
    CANFrameModel --> FramePlaybackWindow
    
    DBCHandler["DBCHandler\nSignal definitions"] --> GraphingWindow
    DBCHandler --> FrameInfoWindow
    
    MainWindow["MainWindow"] --> |"framesUpdated signal"| GraphingWindow
    MainWindow --> |"framesUpdated signal"| FrameInfoWindow
    MainWindow --> |"framesUpdated signal"| FlowViewWindow
    MainWindow --> |"framesUpdated signal"| FramePlaybackWindow
```

When new frames arrive, all analysis tools are notified via the `framesUpdated` signal and can update their views accordingly.

Sources: [graphingwindow.cpp:86](). [frameinfowindow.cpp:34](). [flowviewwindow.cpp:130](). [frameplaybackwindow.cpp:78]().

### Cross-Window Communication

The analysis tools can communicate with each other to provide synchronized views:

1. **Time Synchronization**: The graphing and flow view windows can synchronize their time positions
2. **ID Selection**: Selected IDs can be shared between windows
3. **Frame Selection**: Double-clicking in one view can center other views on the same frame

This integration allows analyzing the same data from different perspectives simultaneously.

Sources: [graphingwindow.cpp:295-312](). [flowviewwindow.cpp:304-348]().

## Summary

SavvyCAN's analysis tools provide comprehensive capabilities for understanding CAN traffic:

| Tool | Primary Purpose | Key Features |
| --- | --- | --- |
| Graphing Window | Visualize signal values over time | Plot extraction, real-time updates, DBC integration |
| Frame Info Window | Statistical analysis of frame data | Byte statistics, timing analysis, histograms |
| Flow View Window | Track data changes dynamically | Reference comparison, bit triggers, playback |
| Frame Playback | Replay captured frames | Sequence management, selective playback, speed control |

These tools work together to provide multiple perspectives on CAN data, from raw bit-level analysis to high-level signal visualization.

---

