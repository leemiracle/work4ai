<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SavvyCAN.pro](SavvyCAN.pro)
- [can_structs.h](can_structs.h)
- [canframemodel.cpp](canframemodel.cpp)
- [canframemodel.h](canframemodel.h)
- [config.h](config.h)
- [mainsettingsdialog.cpp](mainsettingsdialog.cpp)
- [mainwindow.cpp](mainwindow.cpp)
- [mainwindow.h](mainwindow.h)
- [ui/mainsettingsdialog.ui](ui/mainsettingsdialog.ui)

</details>



The Core Components of SavvyCAN form the fundamental architecture that powers the application's ability to capture, store, display, and analyze CAN bus data. This page explains the central structural elements and how they interact to provide the foundation for all SavvyCAN capabilities.

For information about specific connection types and hardware interfacing, see [CAN Bus Connections](#3). For details on data persistence mechanisms, see [Data Persistence](#4).

## Application Architecture Overview

```mermaid
classDiagram
    class MainWindow {
        -CANFrameModel *model
        -DBCHandler *dbcHandler
        -FrameSenderObject *frameSender
        -QElapsedTimer *elapsedTime
        -QTimer updateTimer
        +getReference()
        +tickGUIUpdate()
        +clearFrames()
        +updateFilterList()
    }
    
    class CANFrameModel {
        -QVector~CANFrame~ frames
        -QVector~CANFrame~ filteredFrames
        -QMap~int,bool~ filters
        -QMap~int,bool~ busFilters
        -DBCHandler *dbcHandler
        +addFrame()
        +addFrames()
        +clearFrames()
        +setFilterState()
        +sortByColumn()
    }
    
    class DBCHandler {
        -static DBCHandler* instance
        -QList~DBCFile*~ loadedFiles
        +getReference()
        +parseDBCFile()
        +findMessage()
    }
    
    class CANConManager {
        -static CANConManager* instance
        -QList~CANConnection*~ connections
        +getInstance()
        +sendFrame()
        +sendFrames()
        +framesReceived()
    }
    
    class FrameFileIO {
        +loadFrameFile()
        +saveFrameFile()
        +writeContinuousNative()
    }
    
    MainWindow --> CANFrameModel : creates and manages
    MainWindow --> DBCHandler : references
    MainWindow --> CANConManager : uses for connections
    MainWindow --> FrameFileIO : uses for file operations
    CANConManager --> CANFrameModel : sends frames to
    CANFrameModel --> DBCHandler : uses for message interpretation
```

This diagram shows the primary core components of SavvyCAN and their relationships. The MainWindow serves as the central controller, managing the CANFrameModel for data storage, interfacing with the DBCHandler for message interpretation, and coordinating with the CANConManager for hardware communication.

Sources: [mainwindow.h:59-232](), [canframemodel.h:27-104](), [mainwindow.cpp:27-255]()

## Data Flow Architecture

```mermaid
flowchart LR
    CAN["CAN Hardware"] <--> |CANFrames| ConMgr["CANConManager"]
    
    ConMgr -->|framesReceived| Model["CANFrameModel"]
    Model -->|filteredFrames| View["UI Views"]
    MainWin["MainWindow"] -->|commands| ConMgr
    MainWin -->|commands| Model
    
    Model -.->|interpretation| DBC["DBCHandler"]
    FileIO["FrameFileIO"] <-->|load/save| Model
    
    MainWin -->|createGraph| Graph["Graphing\nWindows"]
    MainWin -->|showInfo| Info["Frame Info\nWindow"]
    MainWin -->|showFlow| Flow["Flow View\nWindow"]
    MainWin -->|playback| Play["Playback\nWindow"]
    
    User -->|"UI Interactions"| MainWin
```

This diagram illustrates how data flows through the core components of SavvyCAN:
1. CAN frames flow between hardware devices and CANConManager
2. CANConManager delivers frames to the CANFrameModel via MainWindow
3. The model stores frames and optionally interprets them using the DBCHandler
4. UI views access the model to display frames in various formats
5. File operations use FrameFileIO to persist frames

Sources: [mainwindow.cpp:144-152](), [canframemodel.cpp:654-759]()

## MainWindow

The MainWindow class is the central controller for the entire application, coordinating all other components and managing the user interface. It serves as the entry point for user interactions and orchestrates the flow of data between different parts of the system.

Key responsibilities:
- Initializing the application and core components
- Creating and managing the CANFrameModel
- Setting up connections to the CANConManager for receiving CAN frames
- Managing UI updates and user interactions
- Launching sub-windows for specialized functions
- Coordinating filtering operations

The MainWindow creates the CANFrameModel during initialization and connects it to the CANConManager to receive frame updates. It also sets up numerous UI elements and their associated handlers:

```mermaid
flowchart TD
    Init["Initialize\nMainWindow"] --> CreateModel["Create\nCANFrameModel"]
    CreateModel --> SetupUI["Setup UI\nComponents"]
    SetupUI --> ConnectSignals["Connect Signal\nHandlers"]
    ConnectSignals --> InitTimer["Initialize\nUpdate Timer"]
    
    subgraph "Key Signal Connections"
        CANConManager -->"framesReceived()" --> Model["CANFrameModel\naddFrames()"]
        Model -->"updatedFiltersList()" --> MainWindow["MainWindow\nupdateFilterList()"]
        UpdateTimer -->"timeout()" --> MainWindow2["MainWindow\ntickGUIUpdate()"]
    end
```

The MainWindow also maintains references to all sub-windows (like graphing windows, frame info windows, etc.) and creates them on demand. It handles application-wide settings and ensures they're applied consistently throughout the program.

Sources: [mainwindow.cpp:28-254](), [mainwindow.h:59-232]()

## CANFrameModel

The CANFrameModel is the data storage and management component that maintains the collection of CAN frames. It provides filtering, sorting, and interpretation capabilities and serves as the data source for all UI elements displaying frame data.

Key features:
- Storing received CAN frames in memory
- Filtering frames by ID and bus
- Supporting normal and overwrite modes (where only the latest frame of each ID is shown)
- Interpreting frames using DBC data
- Providing data to UI components in various formats

### Frame Storage Structure

```mermaid
classDiagram
    class CANFrameModel {
        -QVector~CANFrame~ frames
        -QVector~CANFrame~ filteredFrames
        -QMap~int,bool~ filters
        -QMap~int,bool~ busFilters
        -bool overwriteDups
        -bool interpretFrames
        +addFrame(frame)
        +addFrames(frames)
        +clearFrames()
        +setFilterState(ID, state)
        +setBusFilterState(bus, state)
    }
    
    class CANFrame {
        +QCanBusFrame baseClass
        +int bus
        +bool isReceived
        +uint64_t timedelta
        +uint32_t frameCount
    }
    
    CANFrameModel --> CANFrame : contains
```

The model maintains two parallel collections of frames:
1. `frames` - The complete set of all frames received
2. `filteredFrames` - The subset of frames matching the current filters

This dual structure allows efficient filtering without modifying the original data. The model also maintains filter maps that track which frame IDs and buses are enabled for display.

Sources: [canframemodel.h:84-103](), [canframemodel.cpp:46-73](), [can_structs.h:11-36]()

### Frame Filtering Mechanism

The filtering system allows users to selectively display only frames matching specific criteria:

```mermaid
flowchart TB
    subgraph "Frame Reception"
        NewFrame["New CANFrame"] --> AddFrame["addFrame()"]
        AddFrame --> CheckFilter["Check against\nfilters"]
        CheckFilter -->|"Matches filter"| AddToFiltered["Add to\nfilteredFrames"]
        CheckFilter -->|"No match"| StoreOnly["Store in frames\nonly"]
    end
    
    subgraph "Filter Updates"
        UIFilter["User changes\nfilter"] --> SetFilter["setFilterState()\nor setBusFilterState()"]
        SetFilter --> RefreshFiltered["Rebuild\nfilteredFrames"]
    end
```

When filters are updated, the model rebuilds the `filteredFrames` collection by applying the new filters to the complete set of frames. This provides instant response to filter changes without requiring data reloading.

Sources: [canframemodel.cpp:203-225](), [canframemodel.cpp:793-820]()

## DBCHandler

The DBCHandler provides facilities for loading, parsing, and applying CAN database (DBC) files, which contain message and signal definitions for interpreting raw CAN data.

Key functions:
- Loading and parsing DBC files
- Maintaining a library of message and signal definitions
- Finding message definitions for specific CAN IDs
- Providing signal decoding services
- Interpreting raw CAN frame data into meaningful values

The DBCHandler is implemented as a singleton, allowing consistent access to DBC data throughout the application. It's referenced by both the MainWindow and the CANFrameModel to provide frame interpretation services.

Sources: [mainwindow.cpp:98](), [canframemodel.cpp:74]()

## Frame Data Management

SavvyCAN prioritizes efficient handling of large volumes of CAN frame data through several optimizations:

1. **Pre-allocation**: The CANFrameModel pre-allocates memory for frames based on system capabilities to avoid frequent reallocations:

```mermaid
flowchart LR
    Init["Initialize\nCANFrameModel"] --> CheckBits["Check System\nWord Size"]
    CheckBits -->|"64-bit"| AllocLarge["Preallocate\n10M frames"]
    CheckBits -->|"32-bit"| AllocSmall["Preallocate\n2M frames"]
    AllocLarge --> Reserve["Reserve Memory\nfor frames and\nfilteredFrames"]
    AllocSmall --> Reserve
```

2. **Overwrite Mode**: To efficiently handle high-volume situations where only the latest state matters, SavvyCAN offers an overwrite mode that maintains only the most recent frame for each ID:

```mermaid
flowchart TD
    Receive["Receive\nFrame"] --> CheckMode["Check\noverwriteDups"]
    CheckMode -->|"false"| AppendFrame["Append to\nframes list"]
    CheckMode -->|"true"| FindExisting["Search for existing\nframe with same ID"]
    FindExisting -->|"Found"| ReplaceFrame["Replace with\nnew frame"]
    FindExisting -->|"Not found"| AddNew["Add as new\nentry"]
```

3. **Cleanup Mechanism**: When frames exceed the pre-allocated capacity, the model automatically removes older frames to make room for new ones, maintaining a sliding window of the most recent data.

Sources: [canframemodel.cpp:46-73](), [canframemodel.cpp:190-197](), [canframemodel.cpp:763-782]()

## Settings Management

SavvyCAN maintains application-wide settings through the Qt settings framework, with the MainWindow and MainSettingsDialog managing these settings.

Key settings categories include:
- Display preferences (hex vs. decimal, time format)
- Visual styles and font settings
- Frame interpretation options
- Auto-scrolling behavior
- File handling preferences

Settings are loaded during application startup and can be modified through the settings dialog. The MainWindow broadcasts settings changes to other components through signals.

```mermaid
flowchart LR
    Settings["QSettings\nStorage"] <-->|Read/Write| MainSettings["MainSettingsDialog"]
    MainSettings -->|"updatedSettings()"| MainWindow
    MainWindow -->|"settingsUpdated()"| Components["Other\nComponents"]
    
    User -->|"Modify settings"| MainSettings
```

Sources: [mainwindow.cpp:376-443](), [mainsettingsdialog.cpp:176-214]()

## Simple Frame Sender

The main window includes a basic frame sending capability through the Simple Frame Sender table. This allows users to quickly set up and send CAN frames without opening the dedicated frame sender window.

The sender supports:
- Enabling/disabling individual frames
- Setting frame ID, data, and bus
- Configuring transmission intervals
- Extended ID and remote frame options

```mermaid
flowchart TD
    Table["Simple Sender\nTable UI"] -->|Cell Changed| Process["processSenderCellChange()"]
    Process --> Update["Update\nFrameSendData"]
    Update --> Queue["Queue in\nFrameSenderObject"]
    
    Timer["Sender Timer"] -->|Timeout| Check["Check enabled\nframes"]
    Check -->|Send| SendCANFrame["CANConManager\nsendFrame()"]
```

The FrameSenderObject handles the actual transmission timing and queuing of frames, while the MainWindow manages the UI and configuration.

Sources: [mainwindow.cpp:465-628](), [mainwindow.h:43-53]()

## Version Management

SavvyCAN maintains version information in the configuration header file. The current version is displayed in the application title bar and used for compatibility checking with connected devices.

| Component | Current Version |
|-----------|----------------|
| SavvyCAN   | 221            |
| GVRET Compatibility | 343   |

The version information helps ensure compatibility between the application and connected hardware devices, particularly GVRET-compatible devices.

Sources: [config.h:1-12](), [mainwindow.cpp:42]()

This document provides an overview of the core components that form the foundation of SavvyCAN. These components work together to provide the basic functionality upon which the more specialized features are built.

---

