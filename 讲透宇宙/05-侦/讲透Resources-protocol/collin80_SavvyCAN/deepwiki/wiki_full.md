# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SavvyCAN.pro](SavvyCAN.pro)
- [can_structs.h](can_structs.h)
- [canframemodel.cpp](canframemodel.cpp)
- [canframemodel.h](canframemodel.h)
- [config.h](config.h)
- [dbc/dbc_classes.cpp](dbc/dbc_classes.cpp)
- [dbc/dbc_classes.h](dbc/dbc_classes.h)
- [dbc/dbchandler.cpp](dbc/dbchandler.cpp)
- [dbc/dbchandler.h](dbc/dbchandler.h)
- [dbc/dbcmaineditor.cpp](dbc/dbcmaineditor.cpp)
- [dbc/dbcsignaleditor.cpp](dbc/dbcsignaleditor.cpp)
- [examples/CarBusAnalyzer.trc](examples/CarBusAnalyzer.trc)
- [framefileio.cpp](framefileio.cpp)
- [framefileio.h](framefileio.h)
- [mainsettingsdialog.cpp](mainsettingsdialog.cpp)
- [mainwindow.cpp](mainwindow.cpp)
- [mainwindow.h](mainwindow.h)
- [pcaplite.cpp](pcaplite.cpp)
- [pcaplite.h](pcaplite.h)
- [ui/mainsettingsdialog.ui](ui/mainsettingsdialog.ui)

</details>



SavvyCAN is a Qt-based cross-platform tool designed for CAN bus analysis, debugging, and reverse engineering. This document provides a high-level overview of the SavvyCAN architecture, core components, and data flow. SavvyCAN allows users to capture, analyze, and manipulate CAN frames from various hardware interfaces or files, with extensive visualization and protocol support capabilities.

## Application Purpose

SavvyCAN enables users to:
- Connect to CAN bus hardware devices via multiple interface types
- Capture, save, and load CAN bus data in numerous file formats
- Visualize CAN data through graphs, flow views, and other specialized displays
- Interpret raw CAN data using DBC (Database CAN) files
- Analyze higher-level protocols built on CAN (ISOTP, UDS, J1939)
- Script custom operations with JavaScript
- Perform CAN bus fuzzing, sniffer operations, and other diagnostic functions

For information about specific components like DBC files or connection management, see the dedicated pages for [DBC File Handling](#5) and [CAN Bus Connections](#3).

## System Architecture

SavvyCAN follows a multi-layered architecture designed to separate UI concerns from data management and hardware interactions.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        MW["MainWindow"]
        CW["Connection Windows"]
        AW["Analysis Windows"]
        PW["Protocol Windows"]
    end
    
    subgraph "Core Data Layer"
        CFM["CANFrameModel"]
        DBCH["DBCHandler"]
        FFIO["FrameFileIO"]
        CCM["CANConManager"]
    end
    
    subgraph "Hardware Interface Layer"
        CC["CANConnection"]
        SB["SerialBus"]
        GVR["GVRET Serial"]
        LAW["LAWICEL Serial"]
        SCN["SocketCAN"]
        MQT["MQTT"]
        CS["CANServer"]
    end
    
    MW -->|"uses"| CFM
    MW -->|"uses"| DBCH
    MW -->|"uses"| FFIO
    MW -->|"uses"| CCM
    
    CW -->|"configures"| CCM
    AW -->|"reads data from"| CFM
    PW -->|"processes frames from"| CFM
    
    CCM -->|"manages"| CC
    CC <-->|"communicates with"| SB
    CC <-->|"communicates with"| GVR
    CC <-->|"communicates with"| LAW
    CC <-->|"communicates with"| SCN
    CC <-->|"communicates with"| MQT
    CC <-->|"communicates with"| CS
    
    CC -->|"provides frames to"| CFM
```

Sources: [mainwindow.cpp:1-100](). [canframemodel.h:1-108](). [SavvyCAN.pro:1-281]().

## Core Components

### MainWindow

The MainWindow serves as the central controller for the entire application. It initializes all core components, manages the main UI, and coordinates communication between different parts of the system.

```mermaid
classDiagram
    class MainWindow {
        -CANFrameModel *model
        -DBCHandler *dbcHandler
        -FrameFileIO fileIO
        -CANConManager connection
        -Various windows/dialogs
        +handleLoadFile()
        +handleSaveFile()
        +showConnectionSettings()
        +toggleCapture()
        +updateFilterList()
    }
    
    MainWindow --> CANFrameModel : uses
    MainWindow --> DBCHandler : uses
    MainWindow --> CANConManager : uses
    MainWindow --> GraphingWindow : creates
    MainWindow --> FrameInfoWindow : creates
    MainWindow --> ConnectionWindow : creates
    MainWindow --> many other windows : creates
```

Sources: [mainwindow.h:58-232](). [mainwindow.cpp:28-100]().

The MainWindow creates and manages various sub-windows for specific functionality, such as:
- ConnectionWindow for managing CAN interfaces
- GraphingWindow for data visualization
- FrameInfoWindow for detailed frame analysis
- Many other specialized windows for protocol analysis, fuzzing, etc.

### CANFrameModel

The CANFrameModel is a central data store for all CAN frames in the application. It implements a Qt model/view framework and provides:

- Storage for raw and filtered CAN frames
- Filtering capabilities by ID and bus
- Data formatting and interpretation
- Integration with DBC files for signal decoding

```mermaid
classDiagram
    class CANFrameModel {
        -QVector~CANFrame~ frames
        -QVector~CANFrame~ filteredFrames
        -QMap~int,bool~ filters
        -QMap~int,bool~ busFilters
        -DBCHandler *dbcHandler
        +addFrame(CANFrame)
        +clearFrames()
        +setFilterState()
        +getListReference()
        +data()
    }
    
    class CANFrame {
        +uint32_t ID
        +QByteArray payload
        +TimeStamp timestamp
        +int bus
        +bool isReceived
    }
    
    CANFrameModel --> CANFrame : contains
    CANFrameModel --> DBCHandler : uses for interpretation
```

Sources: [canframemodel.h:27-104](). [canframemodel.cpp:10-100](). [can_structs.h:11-36]().

### Connection Management

SavvyCAN implements a flexible system for connecting to various CAN hardware interfaces:

```mermaid
classDiagram
    class CANConManager {
        -List~CANConnection~ connections
        +getInstance()
        +addConnection()
        +removeConnection()
        +sendFrame()
    }
    
    class CANConnection {
        <<abstract>>
        #port: QString
        #CANBus settings
        +start()
        +stop()
        +sendFrame()
        #piStarted()*
        #piStop()*
        #piSendFrame()*
    }
    
    CANConManager "1" --> "*" CANConnection : manages
    
    CANConnection <|-- SerialBusConnection
    CANConnection <|-- GVRetSerial
    CANConnection <|-- LAWICELSerial
    CANConnection <|-- MQTT_BUS
    CANConnection <|-- SocketCAN
    CANConnection <|-- CANServer
```

Sources: [mainwindow.cpp:142-150](). [connections/canconmanager.h](). [connections/canconnection.h]().

### Frame File I/O

The FrameFileIO class provides static methods for loading and saving CAN frames in various file formats:

```mermaid
classDiagram
    class FrameFileIO {
        <<static methods>>
        +loadFrameFile(QString, QVector~CANFrame~*)
        +saveFrameFile(QString, QVector~CANFrame~*)
        +autoDetectLoadFile()
        +loadCRTDFile()
        +loadNativeCSVFile()
        +saveCRTDFile()
        +saveNativeCSVFile()
        +many other format methods()
    }
```

Sources: [framefileio.h:18-107](). [framefileio.cpp:31-160]().

Supported file formats include:
- GVRET native CSV
- BusMaster logs
- CRTD format
- Vector trace files
- CANDump/Kayak logs
- Wireshark PCAP files
- Many others

### DBC File Handling

DBC files provide context for interpreting raw CAN data by defining messages, signals, and their relationships:

```mermaid
classDiagram
    class DBCHandler {
        -List~DBCFile~ loadedFiles
        +getReference()
        +loadDBCFile()
        +findMessage()
        +findSignalByName()
    }
    
    class DBCFile {
        -DBCMessageHandler *messageHandler
        -List~DBC_NODE~ nodes
        -List~DBC_ATTRIBUTE~ attributes
        +findNodeByName()
        +loadFile()
        +saveFile()
    }
    
    class DBCMessageHandler {
        -List~DBC_MESSAGE~ messages
        +findMsgByID()
        +addMessage()
        +removeMessage()
    }
    
    class DBC_MESSAGE {
        +uint32_t ID
        +QString name
        +unsigned int len
        +DBC_NODE *sender
        +List~signals~ sigHandler
    }
    
    class DBC_SIGNAL {
        +QString name
        +int startBit
        +int signalSize
        +bool intelByteOrder
        +double factor
        +double bias
        +processAsText()
    }
    
    DBCHandler --> DBCFile : manages
    DBCFile --> DBCMessageHandler : contains
    DBCMessageHandler --> DBC_MESSAGE : contains
    DBC_MESSAGE --> DBC_SIGNAL : contains
```

Sources: [dbc/dbchandler.h:20-129](). [dbc/dbchandler.cpp:17-100](). [dbc/dbc_classes.h:17-179]().

## Data Flow

Understanding how data flows through SavvyCAN is key to working with the application:

```mermaid
flowchart TD
    CANBUS["CAN Bus Hardware"]
    CONNS["CANConnection Implementations"]
    CCM["CANConManager"]
    MW["MainWindow"]
    CFM["CANFrameModel"]
    VIEWS["UI Views Windows"]
    FILES["Files (Load/Save)"]
    FFIO["FrameFileIO"]
    DBC["DBC Files"]
    DBCH["DBCHandler"]
    
    CANBUS <--> CONNS
    CONNS --> |"framesReceived"| CCM
    CONNS <-- |"sendFrame"| CCM
    
    CCM --> |"framesReceived"| MW
    MW --> |"sendFrame"| CCM
    
    MW --> |"addFrames"| CFM
    CFM --> |"data"| VIEWS
    
    FILES <--> |"read/write"| FFIO
    FFIO --> |"frames"| MW
    MW --> |"frames"| FFIO
    
    DBC <--> DBCH
    DBCH --> |"decode messages"| MW
    DBCH <-- |"lookup"| CFM
```

Sources: [mainwindow.cpp:142-200](). [canframemodel.cpp:399-500]().

### Data Capture Flow

1. CAN frames are received from hardware through CANConnection implementations
2. CANConManager receives these frames and signals their arrival
3. MainWindow receives the framesReceived signal and adds frames to the CANFrameModel
4. CANFrameModel stores frames and optionally filters them based on ID/bus
5. UI views update to show the new data

### Data Interpretation Flow

1. CANFrameModel uses DBCHandler to interpret raw CAN data
2. DBC definitions map CAN IDs to messages and bit positions to signals
3. When a frame is displayed, it's optionally decoded using DBC information
4. The decoded values are shown in the UI alongside or instead of raw values

### File Operations Flow

1. User requests to load or save a file
2. MainWindow calls appropriate FrameFileIO method
3. FrameFileIO reads/writes the file in the selected format
4. Loaded frames are added to the CANFrameModel
5. UI is updated to reflect the loaded data

## Configuration and Settings

SavvyCAN uses Qt's QSettings for storing user preferences:

- Display formats (hex/decimal, timestamp format)
- Window positions and sizes
- DBC file associations
- Connection configurations
- Default behaviors

The MainSettingsDialog provides a user interface for configuring these settings.

Sources: [mainsettingsdialog.cpp:13-100](). [ui/mainsettingsdialog.ui:1-50]().

## Version Information

SavvyCAN's version is defined in the config.h file. The application requires Qt 5.14 or newer due to dependencies on QtSerialBus and other components. The application is compatible with Windows, macOS, and Linux platforms.

Sources: [config.h:1-13](). [README.md:1-50]().

## Conclusion

SavvyCAN provides a comprehensive toolset for CAN bus analysis through a modular architecture that separates UI concerns, data management, and hardware interaction. This design allows for flexibility in supporting various CAN interfaces, file formats, and analysis methods. For more detailed information about specific components, refer to the dedicated pages in this wiki.

---

# Page: Core Components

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

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SavvyCAN.pro](SavvyCAN.pro)
- [can_structs.h](can_structs.h)
- [mainwindow.cpp](mainwindow.cpp)
- [mainwindow.h](mainwindow.h)

</details>



The Main Window serves as the central user interface and control hub for SavvyCAN. It provides a comprehensive view of CAN bus data, manages connections to hardware devices, and offers access to all analysis and manipulation tools in the application. This page details the structure, functionality, and implementation of the Main Window component.

For information about the underlying data model, see [CAN Frame Model](#2.2).

## Overview and Structure

The Main Window is implemented through the `MainWindow` class which inherits from Qt's `QMainWindow`. It acts as both a view for displaying CAN data and a controller that coordinates between the user interface, data model, connections, and analysis tools.

### Main Window Components

```mermaid
graph TD
    MainWindow["MainWindow Class"]
    
    subgraph "Core Components"
        Model["CANFrameModel"]
        ConManager["CANConManager"]
        DBCHandler["DBCHandler"]
        FrameSender["FrameSenderObject"]
    end
    
    subgraph "UI Elements"
        Menu["Menu Bar"]
        FramesView["CAN Frames View"]
        FilterSection["Filtering Section"]
        SimpleSender["Simple Sender Section"]
        StatusBar["Status Bar"]
    end
    
    subgraph "Child Windows"
        GraphingWindows["Graphing Windows"]
        FrameInfoWindow["Frame Info Window"]
        FlowViewWindow["Flow View Window"]
        FrameSenderWindow["Frame Sender Window"]
        PlaybackWindow["Playback Window"]
        OtherWindows["Other Analysis Tools"]
    end
    
    MainWindow --> Model
    MainWindow --> ConManager
    MainWindow --> DBCHandler
    MainWindow --> FrameSender
    
    MainWindow --> Menu
    MainWindow --> FramesView
    MainWindow --> FilterSection
    MainWindow --> SimpleSender
    MainWindow --> StatusBar
    
    MainWindow --> GraphingWindows
    MainWindow --> FrameInfoWindow
    MainWindow --> FlowViewWindow
    MainWindow --> FrameSenderWindow
    MainWindow --> PlaybackWindow
    MainWindow --> OtherWindows
```

Sources: [mainwindow.h:59-231](), [mainwindow.cpp:28-253]()

## User Interface

The Main Window UI consists of several key sections:

### Menu System

The menu bar provides access to all the major functions in SavvyCAN, including:

- File operations (load/save CAN data)
- Connection settings
- Analysis tools
- Configuration options

All menu items are connected to their respective slots in the MainWindow constructor:

```mermaid
graph LR
    subgraph "Menu Actions"
        FileMenu["File Menu Actions"]
        ConnectionMenu["Connection Menu Actions"]
        ToolsMenu["Analysis Tools Actions"]
        SettingsMenu["Settings Actions"]
    end
    
    subgraph "Handler Methods"
        LoadFile["handleLoadFile()"]
        SaveFile["handleSaveFile()"]
        Connection["showConnectionSettingsWindow()"]
        GraphingWindow["showGraphingWindow()"]
        FrameInfo["showFrameDataAnalysis()"]
        Settings["showSettingsDialog()"]
    end
    
    FileMenu --> LoadFile
    FileMenu --> SaveFile
    ConnectionMenu --> Connection
    ToolsMenu --> GraphingWindow
    ToolsMenu --> FrameInfo
    SettingsMenu --> Settings
```

Sources: [mainwindow.cpp:107-140]()

### CAN Frames View

The central table view displays CAN frames with the following columns:

| Column | Description |
|--------|-------------|
| Time Stamp | When the frame was received |
| ID | The CAN frame identifier (in hex by default) |
| Extended | Whether the frame uses extended ID format |
| Remote | Whether it's a remote frame |
| Direction | Whether the frame was received or transmitted |
| Bus | Which CAN bus the frame was received on |
| Length | The number of data bytes in the frame |
| ASCII | ASCII representation of the data bytes |
| Data | The actual data bytes (and decoded signals when using DBC files) |

The view is configured in the MainWindow constructor and uses a QSortFilterProxyModel to enable sorting:

```
ui->canFramesView->setModel(proxyModel);
```

Sources: [mainwindow.cpp:45-49](), [mainwindow.cpp:69-73]()

### Filtering Section

The filtering section allows showing or hiding specific frames based on:

1. Frame IDs - The list on the left shows all unique frame IDs
2. Bus IDs - The list on the right shows all available CAN buses

Each entry can be individually checked/unchecked to show/hide the corresponding frames. Buttons at the bottom allow selecting all or none of the filters.

Sources: [mainwindow.cpp:873-932](), [mainwindow.cpp:933-956]()

### Simple Sender Section

The simple sender provides a table for quickly configuring and sending CAN frames:

| Column | Description |
|--------|-------------|
| En | Enable checkbox for the frame |
| Bus | Which bus to send on |
| ID | CAN ID (in hex) |
| Ext | Whether to use extended format |
| Rem | Whether to send as a remote frame |
| Data | Data bytes to send |
| Interval | How often to send (ms) |
| Count | How many times the frame has been sent |

New rows are added automatically when the last row is modified.

Sources: [mainwindow.cpp:233-247](), [mainwindow.cpp:465-628]()

### Status Bar

The status bar displays:

- Connection status (how many buses are connected)
- Currently loaded file (if any)
- Help text (press F1 for help)
- Frame statistics (count and frames per second)

Sources: [mainwindow.cpp:169-181](), [mainwindow.cpp:980-984]()

## Key Functionalities

### Frame Capture and Management

```mermaid
sequenceDiagram
    participant CAN as "CAN Bus"
    participant Conn as "CANConnection"
    participant ConMgr as "CANConManager"
    participant MainWin as "MainWindow"
    participant Model as "CANFrameModel"
    participant View as "CAN Frames View"
    
    CAN->>Conn: "CAN Frame"
    Conn->>ConMgr: "framesReceived()"
    ConMgr->>MainWin: "framesReceived signal"
    MainWin->>Model: "addFrames()"
    Model->>View: "dataChanged signal"
    
    Note over MainWin,Model: GUI Update Timer (250ms)
    MainWin->>Model: "sendBulkRefresh()"
    Model->>MainWin: "return frame count"
    MainWin->>View: "update display"
    
    Note over MainWin,Conn: For sending frames
    MainWin->>ConMgr: "sendFrame()"
    ConMgr->>Conn: "sendFrame()"
    Conn->>CAN: "CAN Frame"
```

Sources: [mainwindow.cpp:148-152](), [mainwindow.cpp:967-1030]()

Frame capture is controlled through:

- Toggle Capture button (`btnCaptureToggle`)
- Clear Frames button (`btnClearFrames`)
- Normalize Timing button (`btnNormalize`)

The GUI is updated through a timer (`updateTimer`) that ticks every 250ms, calling `tickGUIUpdate()` to refresh the display and update statistics.

Sources: [mainwindow.cpp:159-165](), [mainwindow.cpp:190-192]()

### File Operations

The Main Window handles loading and saving CAN frame data:

- `handleLoadFile()`: Opens a file dialog and loads frames from selected file
- `handleSaveFile()`: Saves all frames to a file
- `handleSaveFilteredFile()`: Saves only the currently filtered frames
- `handleContinousLogging()`: Toggles continuous logging to a file

SavvyCAN supports multiple file formats, with the actual file I/O handled by the `FrameFileIO` class.

Sources: [mainwindow.cpp:1078-1197]()

### Settings Management

Application settings are loaded and saved through:

- `readSettings()`: Loads saved window size, positions, column widths
- `writeSettings()`: Saves current window settings
- `readUpdateableSettings()`: Loads settings that can be changed during runtime

Updates to settings are applied throughout the application via the `settingsUpdated()` signal.

Sources: [mainwindow.cpp:376-463]()

### Integration with Other Components

The Main Window interacts with several core components:

1. **CANFrameModel** - Stores and manages frame data
   ```
   model = new CANFrameModel(this);
   ```

2. **CANConManager** - Manages connections to CAN hardware
   ```
   connect(CANConManager::getInstance(), &CANConManager::framesReceived, model, &CANFrameModel::addFrames);
   ```

3. **DBCHandler** - Interprets CAN frames using DBC files
   ```
   dbcHandler = DBCHandler::getReference();
   ```

4. **Sub-windows** - Various analysis tools accessed through menu items

Sources: [mainwindow.cpp:44](), [mainwindow.cpp:149](), [mainwindow.cpp:98]()

## Child Windows Management

The Main Window manages references to all possible child windows and creates them on demand:

```cpp
void MainWindow::showGraphingWindow()
{
    // Create window if it doesn't exist yet
    // Show window
    // Keep track of the window reference
}
```

When the application is closed, all child windows are properly shut down through the `killEmAll()` method.

Sources: [mainwindow.cpp:267-314]()

## Technical Implementation

### Initialization

The MainWindow constructor:

1. Sets up the UI from the `.ui` file
2. Creates the CANFrameModel
3. Sets up a proxy model for sorting
4. Reads saved settings
5. Configures the table view and its headers
6. Connects signals and slots
7. Initializes status indicators and statistics
8. Creates the simple sender and frame sender object

Sources: [mainwindow.cpp:28-253]()

### Event Handling

The Main Window handles various events:

- Menu actions - Through connected slots
- Table view interactions - Through connected signals
- Filter changes - Through item change handlers
- Keyboard shortcuts - Through an event filter

The event filter particularly handles the F1 key to show context-sensitive help.

Sources: [mainwindow.cpp:350-367]()

### Frame Processing

When frames are received:

1. `CANConManager` emits the `framesReceived` signal
2. The frames are added to the model
3. If continuous logging is enabled, frames are also written to the log file
4. The GUI update timer periodically refreshes the view

The Main Window also handles frame filtering and sorting based on user inputs.

Sources: [mainwindow.cpp:967-1030]()

### Cleanup

When closing:

1. The application checks for unsaved DBC files
2. Settings are saved
3. All child windows are closed via `killEmAll()`
4. All component objects are deleted

Sources: [mainwindow.cpp:325-348]()

## Summary

The Main Window serves as the central hub of SavvyCAN, providing:

1. A comprehensive view of CAN frames
2. Control of frame capture and filtering
3. Access to file operations
4. Integration with all analysis tools
5. Management of application settings

Its role as both view and controller allows it to effectively coordinate all aspects of CAN bus analysis and interaction within the application.

---

# Page: CAN Frame Model

# CAN Frame Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canframemodel.cpp](canframemodel.cpp)
- [canframemodel.h](canframemodel.h)
- [config.h](config.h)
- [mainsettingsdialog.cpp](mainsettingsdialog.cpp)
- [ui/mainsettingsdialog.ui](ui/mainsettingsdialog.ui)
- [utility.cpp](utility.cpp)
- [utility.h](utility.h)

</details>



## Purpose and Overview

The CAN Frame Model is a core component of SavvyCAN that stores, manages, and provides access to CAN frames captured from CAN buses. It serves as the central data model for the application, implementing Qt's Model-View pattern to display CAN data in various UI components. This document explains how CAN frames are stored, managed, filtered, and displayed within the application.

The CAN Frame Model sits between the Connection Manager (which receives frames from CAN hardware) and the various UI views that display or interact with the frames.

Sources: [canframemodel.h:26-32](), [canframemodel.cpp:46-86]()

## System Architecture

The following diagram illustrates how the CAN Frame Model fits within SavvyCAN's architecture:

```mermaid
flowchart TD
    subgraph "Hardware Layer"
        CANBus["CAN Bus Hardware"]
    end

    subgraph "Connection Layer"
        CANConnections["CAN Connections"]
        CANConManager["CANConManager"]
    end

    subgraph "Data Layer"
        CANFrameModel["CANFrameModel"]
        FrameFileIO["FrameFileIO"]
        DBCHandler["DBCHandler"]
    end

    subgraph "UI Layer"
        MainWindow["MainWindow"]
        Graphing["Graphing Window"]
        FrameInfo["Frame Info Window"]
        FlowView["Flow View Window"]
        OtherViews["Other Views"]
    end

    CANBus --> CANConnections
    CANConnections --> CANConManager
    CANConManager -->|"addFrames()"| CANFrameModel
    FrameFileIO -->|"insertFrames()"| CANFrameModel
    CANFrameModel -->|"getListReference()"| MainWindow
    CANFrameModel -->|"getFilteredListReference()"| Graphing
    CANFrameModel -->|"getFilteredListReference()"| FrameInfo
    CANFrameModel -->|"getFilteredListReference()"| FlowView
    CANFrameModel -->|"getFilteredListReference()"| OtherViews
    DBCHandler -.->|"used for frame interpretation"| CANFrameModel
```

Sources: [canframemodel.h:85-90](), [canframemodel.cpp:73-76]()

## Data Structure

The CANFrameModel manages two primary collections of CAN frames:

```mermaid
classDiagram
    class CANFrameModel {
        -QVector~CANFrame~ frames
        -QVector~CANFrame~ filteredFrames
        -QMap~int, bool~ filters
        -QMap~int, bool~ busFilters
        -bool interpretFrames
        -bool overwriteDups
        -TimeStyle timeStyle
        +addFrame(CANFrame, bool)
        +addFrames(CANConnection*, QVector~CANFrame~)
        +clearFrames()
        +sendRefresh()
        +setFilterState(uint, bool)
        +getListReference() const
        +getFilteredListReference() const
    }

    class CANFrame {
        +uint32_t frameId()
        +QByteArray payload()
        +QCanBusFrame::TimeStamp timeStamp()
        +bool isReceived
        +uint32_t bus
        +uint32_t frameCount
        +int64_t timedelta
    }

    CANFrameModel "1" o-- "*" CANFrame : contains
```

- **frames**: Contains all CAN frames captured since the last clear operation
- **filteredFrames**: Contains only frames that pass the current ID and bus filters
- **filters**: Maps CAN IDs to boolean values indicating whether to show/hide frames with that ID
- **busFilters**: Maps bus IDs to boolean values indicating whether to show/hide frames from that bus

Sources: [canframemodel.h:85-89](), [canframemodel.cpp:68-72]()

## Column Model

The CANFrameModel displays frames in a tabular format with the following columns:

| Column Name | Description |
|-------------|-------------|
| TimeStamp   | When the frame was transmitted or received |
| FrameId     | The CAN ID (11-bit standard or 29-bit extended) |
| Extended    | Whether the frame uses extended (29-bit) CAN ID |
| Remote      | Whether the frame is a remote frame or frame count in overwrite mode |
| Direction   | Whether the frame was transmitted (Tx) or received (Rx) |
| Bus         | The bus number where the frame was captured |
| Length      | The length of the frame's data in bytes |
| ASCII       | The frame data interpreted as ASCII characters |
| Data        | The raw frame data in hex or decimal format |

Sources: [canframemodel.h:14-25](), [canframemodel.cpp:596-618]()

## Key Operations

### Adding Frames

CAN frames can be added to the model through two main pathways:

1. **Single Frame Addition**: 
   - The `addFrame(CANFrame, bool)` method adds a single frame
   - Automatically adds new CAN IDs and bus numbers to the filter maps
   - Handles overwrite mode logic if enabled

2. **Bulk Frame Addition**:
   - The `addFrames(CANConnection*, QVector<CANFrame>)` method adds multiple frames at once
   - Used by the Connection Manager when receiving frames from CAN hardware
   - The `insertFrames(QVector<CANFrame>)` method is used when loading frames from files

Sources: [canframemodel.cpp:654-758](), [canframemodel.cpp:762-790](), [canframemodel.cpp:877-909]()

### Frame Filtering

The model implements a comprehensive filtering system:

```mermaid
flowchart LR
    AllFrames["All Frames\n(frames vector)"]
    IDFilters["CAN ID Filters\n(filters map)"]
    BusFilters["Bus Filters\n(busFilters map)"]
    FilteredFrames["Filtered Frames\n(filteredFrames vector)"]
    
    AllFrames --> IDFilters
    IDFilters --> |"Pass"| BusFilters
    IDFilters --> |"Fail"| Reject["Rejected"]
    BusFilters --> |"Pass"| FilteredFrames
    BusFilters --> |"Fail"| Reject
```

- Filters are automatically created for each unique CAN ID and bus number
- Filter states can be modified through `setFilterState()`, `setBusFilterState()`, and `setAllFilters()` methods
- Filter states can be saved to and loaded from files
- When filters change, the `sendRefresh()` method rebuilds the filteredFrames collection

Sources: [canframemodel.cpp:203-226](), [canframemodel.cpp:793-822](), [canframemodel.cpp:927-973]()

### Overwrite Mode

The model supports an "overwrite mode" that consolidates duplicate frames (frames with the same ID on the same bus):

- When enabled, only the most recent frame for each unique ID/bus combination is displayed
- Shows frame count and time delta between frames with the same ID
- Implemented in the `recalcOverwrite()` method

Sources: [canframemodel.cpp:190-196](), [canframemodel.cpp:345-398]()

## Display Options

The CAN Frame Model offers several display options that affect how frames are presented:

### Time Display Options

Four time display styles are supported, configured via `setTimeStyle()`:

1. **Seconds**: Display time in seconds with fractional part
2. **Microseconds**: Display time in microseconds (integer)
3. **Milliseconds**: Display time in milliseconds (decimal)
4. **System Clock**: Display time as formatted date/time

The time format for system clock mode can be customized with the `setTimeFormat()` method.

Sources: [utility.h:15-21](), [canframemodel.cpp:104-113](), [canframemodel.cpp:132-138]()

### Data Display Format

Data can be displayed in either hexadecimal or decimal format, configured via `setHexMode()`:

- Affects both CAN IDs and data bytes
- Implemented using utility functions in the `Utility` class

Sources: [canframemodel.cpp:93-102](), [utility.h:118-168]()

### DBC Interpretation

When DBC interpretation is enabled (via `setInterpretMode()`), the model will:

1. Look up each frame in the DBC database
2. If a matching message is found, display the interpreted signal values
3. Optionally apply message-specific colors to the frame display

Sources: [canframemodel.cpp:116-130](), [canframemodel.cpp:547-578]()

## Memory Management

The CAN Frame Model is designed to handle large quantities of frames efficiently:

- Pre-allocates memory for frame storage based on system architecture (32/64-bit)
- Default pre-allocation: 2 million frames on 32-bit systems, 10 million on 64-bit systems
- Automatically removes older frames when nearing capacity limit
- This pre-allocation size can be configured in the application settings

Sources: [canframemodel.cpp:46-72](), [canframemodel.cpp:764-780](), [mainsettingsdialog.cpp:95-107]()

## Integration with Other Components

The CAN Frame Model interacts with several other SavvyCAN components:

1. **Connection Manager**: Provides frames to the model via the `addFrames()` method
2. **DBC Handler**: Used to interpret frame data when DBC interpretation is enabled
3. **Main Window**: Displays frames using Qt's model/view framework
4. **Other Windows**: Access frame data via the `getListReference()` and `getFilteredListReference()` methods
5. **Frame File I/O**: Loads frames into the model via the `insertFrames()` method

Sources: [canframemodel.cpp:73-76](), [canframemodel.cpp:762-790](), [canframemodel.cpp:989-997]()

## Configuration Settings

Many aspects of the CAN Frame Model can be configured through the application settings dialog:

- Display format (hex/decimal)
- Time display style
- DBC interpretation options
- Frame pre-allocation size
- Bytes per display line

These settings are persisted through the QSettings system and restored when the application starts.

Sources: [mainsettingsdialog.cpp:29-108](), [mainsettingsdialog.cpp:177-210](), [ui/mainsettingsdialog.ui:80-85]()

## Performance Considerations

The CAN Frame Model includes several optimizations for performance:

1. **Memory Pre-allocation**: Prevents costly reallocations during operation
2. **Filtered List**: Maintains a separate filtered list to reduce filtering overhead
3. **Batch Updates**: Supports adding multiple frames at once to reduce update notifications
4. **Custom Sorting**: Implements efficient custom sorting algorithms for large frame collections

Sources: [canframemodel.cpp:46-72](), [canframemodel.cpp:232-341](), [canframemodel.cpp:833-850]()

---

# Page: CAN Bus Connections

# CAN Bus Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [connections/canbus.cpp](connections/canbus.cpp)
- [connections/canbus.h](connections/canbus.h)
- [connections/canconmanager.cpp](connections/canconmanager.cpp)
- [connections/canconmanager.h](connections/canconmanager.h)
- [connections/canconnection.cpp](connections/canconnection.cpp)
- [connections/canconnection.h](connections/canconnection.h)
- [connections/canconnectionmodel.h](connections/canconnectionmodel.h)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/connectionwindow.cpp](connections/connectionwindow.cpp)
- [connections/connectionwindow.h](connections/connectionwindow.h)
- [connections/gvretserial.cpp](connections/gvretserial.cpp)
- [connections/gvretserial.h](connections/gvretserial.h)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)
- [ui/connectionwindow.ui](ui/connectionwindow.ui)

</details>



This document explains how SavvyCAN establishes and manages connections to CAN hardware devices. It covers the architecture of the connection system, available connection types, and how CAN frames flow through the system. For information on how to use the Connection Window interface, see [Connection Window](#3.3).

## Connection Architecture

SavvyCAN uses a layered architecture to handle CAN bus connections, allowing it to support multiple hardware types through a common interface.

### Diagram: Connection System Architecture

```mermaid
classDiagram
    class CANConManager {
        -instance: CANConManager*
        -connections: List~CANConnection~
        +getInstance()
        +add(CANConnection*)
        +remove(CANConnection*)
        +sendFrame(CANFrame)
        +getNumBuses()
    }
    
    class CANConnection {
        <<abstract>>
        #port: QString
        #driver: QString
        #mBusData: QVector~BusData~
        +start()
        +stop()
        +sendFrame(CANFrame)
        #piSendFrame(CANFrame)*
    }
    
    class SerialBusConnection {
        -mDev_p: QCanBusDevice*
        +SerialBusConnection(portName, driverName)
        #piSendFrame(CANFrame)
    }
    
    class GVRetSerial {
        -serial: QSerialPort*
        -tcpClient: QTcpSocket*
        +GVRetSerial(portName, useTcp)
        #piSendFrame(CANFrame)
    }
    
    class LAWICELSerial {
        -serial: QSerialPort*
        +LAWICELSerial(portName, serialSpeed)
        #piSendFrame(CANFrame)
    }
    
    class MQTT_BUS {
        -mqttClient: QMQTT::Client*
        +MQTT_BUS(topicName)
        #piSendFrame(CANFrame)
    }
    
    class CANserver {
        -_udpClient: QUdpSocket*
        +CANserver(serverAddressString)
        #piSendFrame(CANFrame)
    }
    
    CANConManager "1" --> "*" CANConnection : manages
    CANConnection <|-- SerialBusConnection
    CANConnection <|-- GVRetSerial
    CANConnection <|-- LAWICELSerial
    CANConnection <|-- MQTT_BUS
    CANConnection <|-- CANserver
```

Sources: [connections/canconmanager.h](), [connections/canconnection.h](), [connections/serialbusconnection.h](), [connections/gvretserial.h](), [connections/lawicel_serial.h](), [connections/mqtt_bus.cpp](), [connections/canserver.cpp]()

The connection system has a central manager (`CANConManager`) that maintains all connections. The `CANConnection` abstract class defines the interface that all connection types must implement. Each connection type handles the specifics of communicating with a particular kind of CAN hardware.

### Key Components

1. **CANConManager**: Singleton class that maintains the list of all active connections and coordinates frame distribution.

2. **CANConnection**: Abstract base class implementing common functionality and defining the interface for specific connection types.

3. **Connection Types**: Concrete implementations for different hardware.

## Connection Types

SavvyCAN supports multiple connection methods to interface with different CAN hardware:

| Connection Type | Description | Transport | Protocol |
|-----------------|-------------|-----------|----------|
| Serial Bus      | Uses Qt's QCanBus API for direct connection to supported devices | USB/Serial | Native QCanBus |
| GVRET Serial    | Generic Vehicle Reverse Engineering Tool protocol | Serial/TCP/UDP | GVRET Binary |
| LAWICEL         | Standard LAWICEL (SLCAN) protocol | Serial | ASCII-based LAWICEL |
| MQTT            | Message Queue Telemetry Transport | Network | MQTT |
| CAN Server      | Network-based CAN server protocol | UDP | CANserver |

### Serial Bus Connection

The SerialBusConnection leverages Qt's QCanBus API to connect directly to supported hardware. This provides native support for many CAN adapters like Vector, PEAK, etc.

```mermaid
flowchart TD
    subgraph "SerialBusConnection"
        A["SerialBusConnection"] --> B["QCanBusDevice"]
        B --> C["Hardware Driver"]
        C --> D["CAN Hardware"]
    end
```

Sources: [connections/serialbusconnection.cpp]()

Key features:
- Leverages Qt's built-in drivers for CAN hardware
- Supports various hardware through a common Qt interface
- CAN-FD capable (depending on hardware)

### GVRET Serial Connection

The GVRET protocol is used by several hardware devices including the EVTV Due and ESP32RET. It supports connecting via serial port, TCP, or UDP.

```mermaid
flowchart TD
    subgraph "GVRetSerial Connection"
        A["GVRetSerial"] --> B{"Connection Type"}
        B -->|Serial| C["QSerialPort"]
        B -->|TCP| D["QTcpSocket"]
        B -->|UDP| E["QUdpSocket"]
        C --> F["GVRET Hardware"]
        D --> F
        E --> F
    end
```

Sources: [connections/gvretserial.cpp:35-330]()

Key features:
- Binary protocol with device capability detection
- Multi-bus support (typically 2-3 CAN buses per device)
- Support for device-specific features (single wire mode, etc.)
- Time synchronization between device and SavvyCAN

### LAWICEL Serial Connection

The LAWICEL protocol (also known as SLCAN) is a widely used ASCII-based protocol supported by many CAN adapters.

```mermaid
flowchart TD
    subgraph "LAWICELSerial Connection"
        A["LAWICELSerial"] --> B["QSerialPort"]
        B --> C["LAWICEL/SLCAN Device"]
    end
```

Sources: [connections/lawicel_serial.cpp:212-251]()

Key features:
- ASCII-based protocol (human-readable commands)
- Widely supported by many adapters 
- Support for standard speed settings
- CAN-FD support in extended implementations

### MQTT Connection

The MQTT connection allows SavvyCAN to connect to a CAN bus via an MQTT broker.

```mermaid
flowchart TD
    subgraph "MQTT Connection"
        A["MQTT_BUS"] --> B["QMQTT::Client"]
        B <-->|Network| C["MQTT Broker"]
        C <--> D["CAN Publisher/Subscriber"]
        D <--> E["CAN Hardware"]
    end
```

Sources: [connections/mqtt_bus.cpp:43-74]()

Key features:
- Network-based connection over standard MQTT protocol
- Secure connection support (SSL/TLS)
- Topic-based frame routing
- Suitable for remote or distributed CAN monitoring

### CAN Server Connection

The CANserver connection uses UDP to connect to CANserver hardware.

```mermaid
flowchart TD
    subgraph "CANserver Connection"
        A["CANserver"] --> B["QUdpSocket"]
        B <-->|UDP| C["CANserver Hardware"]
        C <--> D["CAN Bus"]
    end
```

Sources: [connections/canserver.cpp:97-146]()

Key features:
- Network-based connection over UDP
- Heartbeat mechanism to maintain connection
- Fixed 3-bus configuration
- Primarily a receive-only implementation

## Frame Transmission Flow

Understanding how CAN frames flow through the system is essential for working with SavvyCAN.

### Diagram: Frame Transmission Flow

```mermaid
sequenceDiagram
    participant U as User Interface
    participant M as CANConManager
    participant C as CANConnection (specific type)
    participant H as Hardware Device
    
    U->>M: sendFrame(frame)
    Note over M: Determine which connection handles this bus
    M->>C: sendFrame(frame with adjusted bus)
    Note over C: Process in thread context if needed
    C->>C: piSendFrame(frame)
    Note over C: Convert to device-specific format
    C->>H: Send formatted data
```

Sources: [connections/canconmanager.cpp:205-238](), [connections/canconnection.cpp:172-194]()

When sending a frame:

1. The UI or other components call `CANConManager::sendFrame()`
2. The manager determines which connection handles the target bus
3. It adjusts the bus ID to be local to that connection
4. The appropriate connection's `sendFrame()` method is called
5. This processes the frame and calls the implementation-specific `piSendFrame()`
6. The connection converts the frame to the format needed by the device
7. The formatted data is sent to the hardware

### Diagram: Frame Reception Flow

```mermaid
sequenceDiagram
    participant H as Hardware Device
    participant C as CANConnection (specific type)
    participant Q as Connection's Frame Queue
    participant M as CANConManager
    participant UI as User Interface
    
    H->>C: Data received (device-specific format)
    Note over C: Parse data into CANFrame
    C->>Q: queue frame
    Note over M: Timer triggers (50Hz)
    M->>C: refreshConnection()
    C->>Q: peek/dequeue frames
    Note over M: Adjust bus numbers to be globally unique
    M->>UI: framesReceived signal
```

Sources: [connections/canconmanager.cpp:99-192](), [connections/serialbusconnection.cpp:168-227]()

When receiving frames:

1. The connection receives data from the hardware
2. It parses the data into one or more `CANFrame` objects
3. Frames are placed in a lock-free queue
4. The `CANConManager` timer (50Hz) triggers a refresh
5. The manager calls `refreshConnection()` on each connection
6. Each connection dequeues frames and sends them to the manager
7. The manager adjusts bus numbers to be globally unique
8. The frames are emitted via the `framesReceived` signal

## Bus Configuration

Each connection maintains configuration for one or more CAN buses. These configurations are managed through the `CANBus` class.

### Diagram: Bus Configuration

```mermaid
classDiagram
    class CANBus {
        -speed: int
        -listenOnly: bool
        -singleWire: bool
        -active: bool
        -canFD: bool
        -dataRate: int
        +setSpeed(int)
        +isListenOnly()
        +isActive()
        +isCanFD()
    }
    
    class BusData {
        +mBus: CANBus
        +mConfigured: bool
        +mTargettedFrames: QVector~CANFltObserver~
    }
    
    class CANConnection {
        #mBusData: QVector~BusData~
        +getBusSettings(int, CANBus&)
        +setBusSettings(int, CANBus)
    }
    
    CANConnection *-- BusData
    BusData *-- CANBus
```

Sources: [connections/canbus.h](), [connections/canconnection.h:140-156](), [connections/serialbusconnection.cpp:79-120]()

Key bus configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| Speed | CAN bus speed in bits per second (e.g., 500000 for 500kbps) |
| Listen Only | When true, the interface only receives frames and doesn't transmit ACKs |
| Single Wire | For CAN buses using single-wire mode (only supported by some hardware) |
| Active | Whether this bus is enabled |
| CAN-FD | Whether to enable CAN-FD mode (higher data rates) |
| Data Rate | The data phase bit rate for CAN-FD |

## Bus Numbering

SavvyCAN assigns global bus numbers to all buses across all connections to ensure each bus has a unique identifier.

```mermaid
flowchart TD
    subgraph "Bus Numbering"
        A["CANConManager"] --> B["Connection 1 (2 buses)"]
        A --> C["Connection 2 (3 buses)"]
        B --> D["Local Bus 0"] --> G["Global Bus 0"]
        B --> E["Local Bus 1"] --> H["Global Bus 1"]
        C --> F["Local Bus 0"] --> I["Global Bus 2"]
        C --> J["Local Bus 1"] --> K["Global Bus 3"]
        C --> L["Local Bus 2"] --> M["Global Bus 4"]
    end
```

Sources: [connections/canconmanager.cpp:78-97](), [connections/canconmanager.cpp:152-192]()

Key points about bus numbering:

1. Each connection has locally numbered buses starting from 0
2. The `CANConManager` assigns global bus numbers based on the order connections were added
3. When sending frames, the global bus number is converted to a local bus number
4. When receiving frames, the local bus number is converted to a global bus number
5. The global numbering is used throughout the UI

## Connection Management UI

The ConnectionWindow provides the interface for managing connections in SavvyCAN.

```mermaid
flowchart TD
    subgraph "Connection Window Interface"
        A["Connection Window"] --> B["Add New Device"]
        A --> C["Configure Bus Settings"]
        A --> D["Monitor Status"]
        A --> E["Debug Console"]
        B --> F["New Connection Dialog"]
        F --> G["Connection Creation"]
        C --> H["Update Bus Settings"]
        H --> I["Send to Device"]
    end
```

Sources: [connections/connectionwindow.cpp:15-89](), [connections/connectionwindow.cpp:248-276]()

The Connection Window provides:

1. A list of currently connected devices
2. Controls to add, remove, or reset connections
3. Bus configuration settings for each connection
4. A debug console for monitoring and interacting with devices
5. Status monitoring for all connected devices

## Conclusion

The CAN Bus Connection system in SavvyCAN provides a flexible, extensible architecture for communicating with various CAN hardware devices. The abstraction layers allow for consistent handling of CAN frames while accommodating the specific requirements of different hardware protocols. 

By providing various connection types and a unified interface, SavvyCAN can work with a wide range of CAN hardware while presenting a consistent experience to users.

---

# Page: Connection Manager

# Connection Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connections/canconconst.h](connections/canconconst.h)
- [connections/canconfactory.cpp](connections/canconfactory.cpp)
- [connections/canconmanager.cpp](connections/canconmanager.cpp)
- [connections/canconmanager.h](connections/canconmanager.h)
- [connections/canconnectionmodel.cpp](connections/canconnectionmodel.cpp)
- [connections/canlogserver.cpp](connections/canlogserver.cpp)
- [connections/canlogserver.h](connections/canlogserver.h)
- [connections/newconnectiondialog.cpp](connections/newconnectiondialog.cpp)
- [connections/newconnectiondialog.h](connections/newconnectiondialog.h)
- [ui/newconnectiondialog.ui](ui/newconnectiondialog.ui)

</details>



## Purpose and Scope

The Connection Manager is the central component in SavvyCAN that handles all CAN bus connections. It manages multiple connections to different CAN hardware interfaces, routes frames between the application and hardware, and maintains proper bus numbering across the system. This component enables interaction with various CAN devices through a unified interface, allowing the rest of the application to send and receive CAN frames without needing to understand the specifics of each hardware type.

For information about the different types of connections supported, see [Connection Types](#3.2). For details about the Connection Window user interface, see [Connection Window](#3.3).

## Architecture Overview

The Connection Manager follows a singleton design pattern built around the `CANConManager` class. This class maintains a collection of `CANConnection` objects, each representing a specific hardware connection to a CAN device or network.

### Connection Manager Class Hierarchy

```mermaid
classDiagram
    class CANConManager {
        -static instance: CANConManager*
        -connections: QList~CANConnection*~
        -timer: QTimer
        -timestampBasis: uint64_t
        +getInstance()
        +add(CANConnection*)
        +remove(CANConnection*)
        +getConnections()
        +sendFrame(CANFrame)
        +framesReceived() signal
    }
    
    class CANConnection {
        <<abstract>>
        #port: QString
        #status: CANCon::status
        +start()
        +stop()
        +sendFrame(CANFrame)
        #piStarted()*
        #piStop()*
        #piSendFrame()*
    }
    
    class CanConFactory {
        +create(type, portName, driverName, speed...)
    }
    
    class CANConnectionModel {
        +add(CANConnection*)
        +remove(CANConnection*)
        +refresh(int)
        +getAtIdx(int)
    }
    
    CANConManager "1" --> "*" CANConnection : manages
    CANConnectionModel --> CANConManager : references
    CanConFactory ..> CANConnection : creates
```

Sources: [connections/canconmanager.h](), [connections/canconmanager.cpp](), [connections/canconfactory.cpp]()

## Key Components

### CANConManager

`CANConManager` is a singleton class that serves as the central hub for all CAN connections in the system. It provides methods for:

1. Managing connections (add, remove, replace)
2. Sending frames to the correct device and bus
3. Collecting frames from all connections
4. Distributing received frames to the rest of the application
5. Maintaining consistent bus numbering across multiple devices

The singleton instance can be accessed using:

```cpp
CANConManager* manager = CANConManager::getInstance();
```

The manager uses a timer to periodically poll all connections for new frames, which are then processed and emitted through the `framesReceived` signal.

Sources: [connections/canconmanager.h:10-85](), [connections/canconmanager.cpp:8-47]()

### Connection Factory

`CanConFactory` is responsible for creating the appropriate `CANConnection` objects based on the requested connection type. It abstracts the creation and configuration of different connection types from the rest of the system.

```mermaid
flowchart TD
    Factory["CanConFactory"]
    Factory -->|"create(GVRET_SERIAL)"| GVRET["GVRetSerial"]
    Factory -->|"create(SERIALBUS)"| SerialBus["SerialBusConnection"]
    Factory -->|"create(LAWICEL)"| LAWICEL["LAWICELSerial"]
    Factory -->|"create(KAYAK)"| SocketCANd["SocketCANd"]
    Factory -->|"create(MQTT)"| MQTT["MQTT_BUS"]
    Factory -->|"create(CANSERVER)"| CANServer["CANserver"]
    Factory -->|"create(CANLOGSERVER)"| CanLogServer["CanLogServer"]
```

Sources: [connections/canconfactory.cpp:13-39]()

### Connection Types

SavvyCAN supports multiple types of CAN hardware through different connection implementations. Each connection type inherits from the abstract `CANConnection` class and implements hardware-specific functionality.

| Connection Type | Enum Value | Hardware Interface | Description |
|-----------------|------------|-------------------|-------------|
| GVRET_SERIAL | `CANCon::GVRET_SERIAL` | Serial | GVRET-compatible boards via serial port |
| REMOTE | `CANCon::REMOTE` | Network | GVRET devices over TCP/IP |
| SERIALBUS | `CANCon::SERIALBUS` | Various | Qt's SerialBus framework (SocketCAN, PeakCAN) |
| LAWICEL | `CANCon::LAWICEL` | Serial | LAWICEL/SLCAN protocol adapters |
| KAYAK | `CANCon::KAYAK` | Network | SocketCAN over Ethernet (socketcand) |
| MQTT | `CANCon::MQTT` | Network | MQTT protocol connections |
| CANSERVER | `CANCon::CANSERVER` | Network | CANserver device connections |
| CANLOGSERVER | `CANCon::CANLOGSERVER` | Network | CanLogServer connections |

Each connection type implements the abstract methods defined in `CANConnection` to provide hardware-specific functionality.

Sources: [connections/canconconst.h:15-27]()

## Bus Management

One of the key responsibilities of the Connection Manager is managing bus numbering across multiple hardware devices. Each hardware connection may expose one or more CAN buses, and the Connection Manager assigns global bus numbers to ensure they can be uniquely identified within the application.

### Global vs. Local Bus Numbering

```mermaid
graph TD
    subgraph "Global Bus Numbering"
        Bus0["Global Bus 0"]
        Bus1["Global Bus 1"]
        Bus2["Global Bus 2"]
        Bus3["Global Bus 3"]
        Bus4["Global Bus 4"]
    end
    
    subgraph "Connection 1: GVRET"
        C1B0["Local Bus 0"]
        C1B1["Local Bus 1"]
    end
    
    subgraph "Connection 2: SocketCAN"
        C2B0["Local Bus 0"]
    end
    
    subgraph "Connection 3: LAWICEL"
        C3B0["Local Bus 0"]
        C3B1["Local Bus 1"]
    end
    
    Bus0 --- C1B0
    Bus1 --- C1B1
    Bus2 --- C2B0
    Bus3 --- C3B0
    Bus4 --- C3B1
```

When sending a frame to a specific bus, the Connection Manager determines which hardware connection is responsible for that bus and translates the global bus number to the local bus number expected by that connection.

Key methods for bus management:
- `getNumBuses()`: Returns the total number of buses in the system
- `getBusBase(CANConnection*)`: Returns the base bus number for a specific connection

Sources: [connections/canconmanager.cpp:78-97](), [connections/canconmanager.cpp:205-238]()

## Frame Routing

The Connection Manager handles the routing of frames between the application and hardware devices in both directions.

### Sending Frames

When the application needs to send a CAN frame, it calls `sendFrame()` or `sendFrames()` on the `CANConManager`. The process is as follows:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant CM as "CANConManager"
    participant Conn as "CANConnection"
    participant HW as "Hardware Device"
    
    App->>CM: sendFrame(frame)
    CM->>CM: Determine responsible connection
    CM->>CM: Adjust bus number (global → local)
    CM->>CM: Set timestamp
    CM->>Conn: sendFrame(adjustedFrame)
    Conn->>HW: Send to hardware
```

The `sendFrame` method in `CANConManager` performs the crucial task of mapping the global bus number to the connection-specific local bus number:

```cpp
// Find which connection handles this bus
foreach (CANConnection* conn, mConns) {
    if (pFrame.bus < (busBase + conn->getNumBuses())) {
        // Adjust bus number to be local to the connection
        workingFrame.bus -= busBase;
        // Set timestamp and send
        return conn->sendFrame(workingFrame);
    }
    busBase += conn->getNumBuses();
}
```

Sources: [connections/canconmanager.cpp:205-238]()

### Receiving Frames

The Connection Manager periodically polls all connections for new frames using a timer-based approach:

```mermaid
sequenceDiagram
    participant HW as "Hardware Device"
    participant Conn as "CANConnection"
    participant CM as "CANConManager"
    participant App as "Application"
    
    HW->>Conn: Frame received
    Conn->>Conn: Queue frame
    Note over CM: Timer triggers every 20ms
    CM->>CM: refreshCanList()
    CM->>Conn: getQueue().peek()
    Conn-->>CM: Return frame
    CM->>CM: Adjust bus number (local → global)
    CM->>App: framesReceived(frames) signal
```

The Manager collects frames from each connection and adjusts their bus numbers to maintain the global bus numbering scheme before forwarding them to the rest of the application.

Sources: [connections/canconmanager.cpp:99-192]()

## Timestamp Management

The Connection Manager provides timestamp synchronization across all connections. It maintains a time basis that can be used to:

1. Set timestamps for outgoing frames
2. Normalize timestamps of incoming frames

The timestamp basis can be configured to use either:
- System time (wall clock)
- Elapsed time since application start

This is handled through the `resetTimeBasis()` and `getTimeBasis()` methods, along with the `mTimestampBasis` and `mElapsedTimer` members.

Sources: [connections/canconmanager.cpp:38-42](), [connections/canconmanager.cpp:129-132]()

## Integration with UI

The Connection Manager integrates with the user interface through the `CANConnectionModel` which adapts the connections list for display in UI components.

```mermaid
classDiagram
    class ConnectionWindow {
        -CANConnectionModel* model
        +handleNewConn()
        +handleConnDoubleClicked()
    }
    
    class CANConnectionModel {
        +add(CANConnection*)
        +remove(CANConnection*)
        +refresh(int)
        +getAtIdx(int)
    }
    
    class NewConnectionDialog {
        +getConnectionType()
        +getPortName()
        +getDriverName()
    }
    
    ConnectionWindow --> CANConnectionModel : uses
    ConnectionWindow --> NewConnectionDialog : creates
    CANConnectionModel --> CANConManager : references
```

The `NewConnectionDialog` collects information needed to create a new connection, which is then created using `CanConFactory` and added to the manager through the model.

Sources: [connections/canconnectionmodel.cpp](), [connections/newconnectiondialog.cpp]()

## API Reference

### CANConManager

| Method | Description |
|--------|-------------|
| `getInstance()` | Returns the singleton instance of the manager |
| `add(CANConnection*)` | Adds a new connection to the manager |
| `remove(CANConnection*)` | Removes a connection from the manager |
| `replace(int idx, CANConnection*)` | Replaces a connection at the specified index |
| `getConnections()` | Returns the list of all connections |
| `getByName(QString)` | Returns a connection by its port name |
| `sendFrame(CANFrame)` | Sends a single frame to the appropriate connection |
| `sendFrames(QList<CANFrame>)` | Sends multiple frames |
| `getNumBuses()` | Returns the total number of buses in the system |
| `getBusBase(CANConnection*)` | Returns the base bus number for a specific connection |
| `resetTimeBasis()` | Resets the timestamp basis used for frame timing |
| `getTimeBasis()` | Returns the current timestamp basis |
| `stopAllConnections()` | Stops all active connections |

### Signals

| Signal | Description |
|--------|-------------|
| `framesReceived(CANConnection*, QVector<CANFrame>&)` | Emitted when new frames are received from a connection |
| `connectionStatusUpdated(int)` | Emitted when the number of active buses changes |

Sources: [connections/canconmanager.h:14-67]()

## Targeted Frame Filtering

The Connection Manager provides a mechanism for components to register interest in specific CAN frames using the `addTargettedFrame` method. This allows for direct notification when frames matching specific criteria are received:

```cpp
bool CANConManager::addTargettedFrame(int pBusId, uint32_t ID, uint32_t mask, QObject *receiver)
```

This feature enables components to efficiently receive only the frames they're interested in without processing all traffic.

Sources: [connections/canconmanager.cpp:254-271](), [connections/canconmanager.h:50-63]()

---

# Page: Connection Types

# Connection Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [connections/canconnection.cpp](connections/canconnection.cpp)
- [connections/canconnection.h](connections/canconnection.h)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/gvretserial.cpp](connections/gvretserial.cpp)
- [connections/gvretserial.h](connections/gvretserial.h)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)

</details>



This page documents the various connection types supported by SavvyCAN for interfacing with CAN bus hardware. It covers the architectural patterns used to implement different connection methods, specific connection implementations, and how they interact with the rest of the SavvyCAN system. For information about how connections are managed in the application, see [Connection Manager](#3.1).

## Architecture Overview

All connection types in SavvyCAN derive from the abstract `CANConnection` base class, which defines a common interface for all hardware connections. This design allows the application to interact with different types of CAN hardware in a consistent manner, while each implementation handles the specifics of its particular protocol.

### Connection Type Hierarchy

```mermaid
classDiagram
    class CANConnection {
        <<abstract>>
        #mNumBuses: int
        #mBusData: QVector~BusData~
        #mSerialSpeed: int
        -mQueue: LFQueue~CANFrame~
        +start()
        +stop()
        +sendFrame(CANFrame)
        +getBusSettings(int, CANBus&)
        +setBusSettings(int, CANBus)
        #piStarted()*
        #piStop()*
        #piGetBusSettings()*
        #piSetBusSettings()*
        #piSendFrame()*
        #piSuspend()*
    }
    
    class SerialBusConnection {
        -mDev_p: QCanBusDevice*
        +SerialBusConnection(portName, driverName, busSpeed, dataRate, canFd)
        #piStarted()
        #piStop()
        #piSendFrame()
    }
    
    class GVRetSerial {
        -serial: QSerialPort*
        -tcpClient: QTcpSocket*
        -useTcp: bool
        -rx_state: STATE
        +GVRetSerial(portName, useTcp)
        #piStarted()
        #piStop()
        #piSendFrame()
    }
    
    class LAWICELSerial {
        -serial: QSerialPort*
        -mBuildLine: QString
        -canFd: bool
        +LAWICELSerial(portName, serialSpeed, lawicelSpeed, canFd, dataRate)
        #piStarted()
        #piStop()
        #piSendFrame()
    }
    
    class MQTT_BUS {
        -mqttClient: QMQTT::Client*
        -topicName: QString
        +MQTT_BUS(topicName)
        #piStarted()
        #piStop()
        #piSendFrame()
    }
    
    class CANserver {
        -_udpClient: QUdpSocket*
        -_heartbeatTimer: QTimer*
        -_canserverAddress: QHostAddress
        +CANserver(serverAddressString)
        #piStarted()
        #piStop()
        #piSendFrame()
    }
    
    CANConnection <|-- SerialBusConnection
    CANConnection <|-- GVRetSerial
    CANConnection <|-- LAWICELSerial
    CANConnection <|-- MQTT_BUS
    CANConnection <|-- CANserver
```

Sources: [connections/canconnection.h:13-334](), [connections/serialbusconnection.h:25-54](), [connections/gvretserial.h:43-110](), [connections/lawicel_serial.h:17-71]()

## Common Connection Interface

The `CANConnection` base class defines a set of methods that all connection types must implement. These methods provide a uniform way to:

- Start and stop the connection
- Configure bus settings
- Send and receive CAN frames
- Suspend and resume capture

Each derived connection class provides its own implementation of these methods through the protected interface methods (prefixed with `pi`).

```mermaid
flowchart TD
    subgraph "CANConnection Interface Methods"
        start["start()"] --> piStarted["piStarted()"]
        stop["stop()"] --> piStop["piStop()"]
        setBusSettings["setBusSettings()"] --> piSetBusSettings["piSetBusSettings()"]
        getBusSettings["getBusSettings()"] --> piGetBusSettings["piGetBusSettings()"]
        sendFrame["sendFrame()"] --> piSendFrame["piSendFrame()"]
        suspend["suspend()"] --> piSuspend["piSuspend()"]
    end
    
    subgraph "Common Functionality"
        queue["Frame Queue Management"]
        threading["Thread Management"]
        status["Connection Status Management"]
        filtering["Frame Filtering"]
    end
    
    piStarted -.- ConnectionSpecific
    piStop -.- ConnectionSpecific
    piSetBusSettings -.- ConnectionSpecific
    piGetBusSettings -.- ConnectionSpecific
    piSendFrame -.- ConnectionSpecific
    piSuspend -.- ConnectionSpecific
    
    subgraph "Connection-Specific Implementation"
        ConnectionSpecific["Implements hardware-specific behavior"]
    end
```

Sources: [connections/canconnection.h:278-321](), [connections/canconnection.cpp:72-211]()

## Supported Connection Types

SavvyCAN supports several types of connections to CAN hardware, each with its own characteristics and configuration options.

### SerialBus Connection

The `SerialBusConnection` class provides access to CAN hardware supported by Qt's QCanBusDevice framework. This includes built-in drivers for:

- SocketCAN (Linux)
- PeakCAN
- TinyCAN
- VirtualCAN
- Other platform-specific CAN drivers

The SerialBus connection creates a QCanBusDevice instance for the specified driver and port, then configures it according to the provided settings.

Key features:
- Supports CAN-FD if the underlying hardware allows it
- Can be configured for listen-only mode
- Automatically attempts reconnection if connection is lost

Sources: [connections/serialbusconnection.cpp:14-265](), [connections/serialbusconnection.h:25-54]()

### GVRET Serial Connection

The `GVRetSerial` class provides connectivity to GVRET-compatible hardware, including:

- CANDue
- EVTV Due
- Macchina M2
- ESP32RET

GVRET devices use a binary protocol over serial, TCP, or UDP connections. The protocol includes commands for:
- Device information
- Bus configuration
- Time synchronization
- CAN frame transmission and reception

The GVRET connection can handle multiple CAN buses (typically 2-3, depending on hardware), with independent configuration for each bus.

Sources: [connections/gvretserial.cpp:11-1152](), [connections/gvretserial.h:43-110]()

### LAWICEL Serial Connection

The `LAWICELSerial` class implements the LAWICEL/SLCAN ASCII protocol for CAN interfaces. This protocol is widely supported by USB-to-CAN adapters and microcontroller-based CAN interfaces.

The protocol uses ASCII commands and responses, making it simpler but less feature-rich than the GVRET protocol. SavvyCAN's implementation includes support for:
- Standard CAN messages
- Extended CAN messages
- CAN-FD (with compatible hardware)

Sources: [connections/lawicel_serial.cpp:12-707](), [connections/lawicel_serial.h:17-71]()

### MQTT Connection

The `MQTT_BUS` class enables SavvyCAN to connect to a MQTT broker for sending and receiving CAN frames over a network. This allows:
- Remote CAN monitoring
- Distributed CAN analysis
- Cloud-based CAN data collection

CAN frames are published to topics based on the CAN ID, and received messages are converted back into CAN frames within SavvyCAN.

Sources: [connections/mqtt_bus.cpp:11-357]()

### CANServer Connection

The `CANserver` class provides support for the CANserver hardware device, which is a specialized CAN interface. It communicates over UDP, with:
- Heartbeat messages to maintain the connection
- Binary protocol for CAN frame data
- Support for multiple buses

Sources: [connections/canserver.cpp:18-238]()

## Connection Type Comparison

| Feature | SerialBus | GVRET | LAWICEL | MQTT | CANServer |
|---------|-----------|-------|---------|------|-----------|
| Protocol | Qt Drivers | Binary | ASCII | MQTT | UDP |
| Connection Medium | Hardware-dependent | Serial/TCP/UDP | Serial | Network | UDP |
| Multi-bus Support | Driver-dependent | Yes (2-3) | Limited | Single | Yes (3) |
| CAN-FD Support | Driver-dependent | Partial | Yes | Yes | No |
| Listen-Only Mode | Yes | Yes | No | Yes | Yes |
| Platform Support | Cross-platform | Cross-platform | Cross-platform | Cross-platform | Cross-platform |
| Bus Configuration | Extensive | Extensive | Basic | N/A | Basic |

## Connection Lifecycle

The lifecycle of a connection in SavvyCAN follows a pattern defined by the `CANConnection` base class, with specific implementations in each derived class.

```mermaid
stateDiagram-v2
    [*] --> Constructed: Constructor called
    Constructed --> Starting: start()
    Starting --> Connected: piStarted() succeeds
    Starting --> NotConnected: piStarted() fails
    Connected --> Suspended: suspend(true)
    Suspended --> Connected: suspend(false)
    Connected --> Stopping: stop()
    Suspended --> Stopping: stop()
    NotConnected --> Stopping: stop()
    Stopping --> [*]: piStop() cleanup
    
    state Connected {
        [*] --> Active
        Active --> ReceiveFrame: Device sends frame
        ReceiveFrame --> ProcessFrame: Frame enqueued
        ProcessFrame --> Active
        Active --> SendFrame: sendFrame() called 
        SendFrame --> TransmitFrame: piSendFrame() implementation
        TransmitFrame --> Active
    }
```

Sources: [connections/canconnection.cpp:72-97](), [connections/canconnection.cpp:101-137](), [connections/canconnection.cpp:172-194]()

### Connection Creation

Connections are instantiated with parameters specific to their type:

- `SerialBusConnection`: Port name, driver name, bus speed, data rate, CAN-FD flag
- `GVRetSerial`: Port name, TCP flag
- `LAWICELSerial`: Port name, serial speed, LAWICEL speed, CAN-FD flag, data rate
- `MQTT_BUS`: Topic name
- `CANserver`: Server address

### Connection Start/Stop

When a connection is started:
1. The `start()` method is called, which may move the connection to a worker thread
2. The `piStarted()` virtual method is called in the derived class
3. The connection attempts to establish communication with the hardware
4. The connection status is updated based on the result

When stopped:
1. The `stop()` method is called
2. The `piStop()` virtual method performs connection-specific cleanup
3. If running in a worker thread, the thread is stopped

Sources: [connections/canconnection.cpp:72-137]()

## Bus Configuration

Each connection type supports configuring one or more CAN buses, with settings appropriate to the hardware.

```mermaid
flowchart TD
    setBusSettings["setBusSettings(busIdx, bus)"] --> checkThread["Check thread context"]
    checkThread --> invokeMethod["Invoke in worker thread if needed"]
    invokeMethod --> piSetBusSettings["piSetBusSettings(busIdx, bus)"]
    
    subgraph "SerialBusConnection Implementation"
        sbCheck["Check bus index"] --> sbDisconnect["Disconnect device"]
        sbDisconnect --> sbCopyConfig["Copy bus config"]
        sbCopyConfig --> sbCheckActive["Check if bus is active"]
        sbCheckActive --> sbSetConfig["Set device configuration"]
        sbSetConfig --> sbConnect["Connect device"]
    end
    
    subgraph "GVRetSerial Implementation"
        gvCheck["Check bus index"] --> gvCopyConfig["Copy bus config"]
        gvCopyConfig --> gvPrepareCmd["Prepare command bytes"]
        gvPrepareCmd --> gvSendCmd["Send command to device"]
    end
    
    subgraph "LAWICELSerial Implementation"
        lawCheck["Check bus index"] --> lawCopyConfig["Copy bus config"]
        lawCopyConfig --> lawPrepareCmd["Prepare ASCII command"]
        lawPrepareCmd --> lawSendCmd["Send command to device"]
    end
    
    piSetBusSettings --> sbCheck
    piSetBusSettings --> gvCheck
    piSetBusSettings --> lawCheck
```

Sources: [connections/canconnection.cpp:157-169](), [connections/serialbusconnection.cpp:79-120](), [connections/gvretserial.cpp:116-227](), [connections/lawicel_serial.cpp:92-128]()

## Frame Transmission and Reception

### Frame Transmission

When sending a frame via a connection:
1. The `sendFrame()` method is called with a CANFrame object
2. The frame is added to the queue for tracking
3. The connection-specific `piSendFrame()` implementation transmits the frame to the hardware

Each connection type implements frame transmission differently:
- `SerialBusConnection`: Uses QCanBusDevice::writeFrame()
- `GVRetSerial`: Formats a binary packet with command ID 0 and the frame data
- `LAWICELSerial`: Formats an ASCII string according to the LAWICEL protocol
- `MQTT_BUS`: Publishes the frame to an MQTT topic based on the CAN ID
- `CANserver`: Currently does not support sending frames

Sources: [connections/canconnection.cpp:172-194](), [connections/serialbusconnection.cpp:123-131](), [connections/gvretserial.cpp:231-272](), [connections/lawicel_serial.cpp:132-199](), [connections/mqtt_bus.cpp:228-267]()

### Frame Reception

Frame reception is handled differently for each connection type:
- `SerialBusConnection`: Connects to QCanBusDevice::framesReceived signal
- `GVRetSerial`: Processes binary data from serial/network in the readSerialData() method
- `LAWICELSerial`: Processes ASCII data from serial in the readSerialData() method
- `MQTT_BUS`: Processes MQTT messages in the clientMessageReceived() method
- `CANserver`: Processes UDP datagrams in the readNetworkData() method

Received frames are:
1. Converted to CANFrame objects
2. Timestamped (using device time or system time)
3. Added to the connection's frame queue
4. Checked against any registered filters for targeted frame handling

```mermaid
flowchart TD
    Device["Hardware Device"] -->|"Raw Data"| ReadData["Read Data Method"]
    ReadData -->|"Parse Protocol"| ExtractFrame["Extract Frame Data"]
    ExtractFrame --> CheckSuspended["Check if Capture Suspended"]
    CheckSuspended -->|"Not Suspended"| GetQueueFrame["Get Frame from Queue"]
    GetQueueFrame --> FillFrameData["Fill Frame Data"]
    FillFrameData --> CheckTargeted["Check for Targeted Frames"]
    CheckTargeted --> QueueFrame["Queue Frame for Processing"]
    CheckSuspended -->|"Suspended"| DiscardFrame["Discard Frame"]
```

Sources: [connections/serialbusconnection.cpp:168-227](), [connections/gvretserial.cpp:574-1085](), [connections/lawicel_serial.cpp:472-641](), [connections/mqtt_bus.cpp:279-313](), [connections/canserver.cpp:146-227]()

## Connection Status Management

Connections maintain a status that indicates whether they are connected to hardware. This status is communicated to the rest of the application through the `status` signal.

Status changes occur:
- After connection attempts (success or failure)
- When disconnection is detected
- When explicitly disconnected

Connection status updates trigger UI updates and affect how the application handles frame transmission requests.

Sources: [connections/canconnection.h:90-91](), [connections/canconnection.cpp:273-279]()

## Summary

SavvyCAN's connection system provides a flexible framework for interfacing with various CAN hardware types through a common API. By implementing the `CANConnection` interface, each connection type handles the specifics of its hardware protocol while maintaining consistent behavior from the application's perspective.

The system supports multiple simultaneous connections, each potentially with multiple buses, allowing SavvyCAN to monitor and interact with complex CAN networks across different hardware interfaces.

---

# Page: Connection Window

# Connection Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connections/canbus.cpp](connections/canbus.cpp)
- [connections/canbus.h](connections/canbus.h)
- [connections/canconconst.h](connections/canconconst.h)
- [connections/canconfactory.cpp](connections/canconfactory.cpp)
- [connections/canconnectionmodel.cpp](connections/canconnectionmodel.cpp)
- [connections/canconnectionmodel.h](connections/canconnectionmodel.h)
- [connections/canlogserver.cpp](connections/canlogserver.cpp)
- [connections/canlogserver.h](connections/canlogserver.h)
- [connections/connectionwindow.cpp](connections/connectionwindow.cpp)
- [connections/connectionwindow.h](connections/connectionwindow.h)
- [connections/newconnectiondialog.cpp](connections/newconnectiondialog.cpp)
- [connections/newconnectiondialog.h](connections/newconnectiondialog.h)
- [ui/connectionwindow.ui](ui/connectionwindow.ui)
- [ui/newconnectiondialog.ui](ui/newconnectiondialog.ui)

</details>



The Connection Window provides the user interface for managing and configuring CAN bus connections in SavvyCAN. It allows users to add, remove, and configure various types of CAN hardware connections, as well as monitor their status. This page explains the Connection Window's features, components, and how they interact with the underlying connection system.

For information about the general connection management system, see [Connection Manager](#3.1). For details on the supported connection types, see [Connection Types](#3.2).

## Overview

The Connection Window serves as the central hub for all connection-related operations in SavvyCAN. It displays all active connections, allows configuration of individual CAN buses, and provides a debug console for troubleshooting.

![Connection Window UI](images/connection_window.png)

The window is divided into three main sections:
1. Connection list - displays all configured connections with their properties
2. Bus configuration panel - allows setting bus parameters for the selected connection
3. Debug console (optional) - provides direct communication with supported devices

Sources: [connections/connectionwindow.cpp:15-89](), [ui/connectionwindow.ui:1-305]()

## Connection Management

### Connection List

The Connection Window displays all current connections in a table view with the following columns:

| Column | Description |
|--------|-------------|
| Type | Connection type (GVRET, SerialBus, LAWICEL, etc.) |
| Subtype | Driver type (primarily for SerialBus connections) |
| Port | Port name or address |
| Buses | Number of buses available on the device |
| Status | Connection status (Connected/Not Connected) |

The list is implemented using a `CANConnectionModel` that interfaces with the `CANConManager` to access and manage the connections.

Sources: [connections/connectionwindow.cpp:29-38](), [connections/canconnectionmodel.cpp:14-54]()

### Creating New Connections

New connections are created by clicking the "Add New Device Connection" button, which opens the `NewConnectionDialog`. This dialog allows selection of:

1. Connection type
2. Port or address
3. Connection-specific settings (speeds, modes, etc.)

```mermaid
sequenceDiagram
    participant "ConnectionWindow" as CW
    participant "NewConnectionDialog" as NCD
    participant "CanConFactory" as CCF
    participant "CANConnection" as CC
    participant "CANConnectionModel" as CCM
    
    CW->>NCD: handleNewConn()
    Note over NCD: User selects connection type, port and settings
    NCD-->>CW: Return connection settings
    CW->>CCF: create(type, port, driver, speeds, etc.)
    CCF-->>CW: Return new connection instance
    CW->>CC: start()
    CW->>CCM: add(connection)
    Note over CW: UI refreshes to show new connection
```

The system supports multiple connection types including:
- GVRET Serial (USB-based CAN interfaces)
- SerialBus (Qt's CAN framework - includes SocketCAN)
- LAWICEL (Serial CAN adapters using SLCAN protocol)
- Remote connections (network-based CAN interfaces)
- Kayak (socketcand protocol)
- MQTT
- CANserver
- CanLogServer

Sources: [connections/connectionwindow.cpp:248-277](), [connections/newconnectiondialog.cpp:58-77](), [connections/canconfactory.cpp:13-39]()

### Removing and Resetting Connections

The Connection Window provides functions to:
- Disconnect and remove a connection (`handleRemoveConn()`)
- Reset a connection (`handleResetConn()`) - stops and recreates the connection

For persistent storage, connections are automatically saved to the application settings when the window is closed and can be restored on startup if the corresponding setting is enabled.

Sources: [connections/connectionwindow.cpp:279-331](), [connections/connectionwindow.cpp:542-611]()

## Bus Configuration

Each CAN connection can expose one or more buses (channels). The Bus Details panel allows configuration of individual buses through a tabbed interface.

```mermaid
classDiagram
    class "ConnectionWindow" {
        -populateBusDetails(int offset)
        -saveBusSettings()
        -currentTabChanged(int newIdx)
    }
    
    class "CANBus" {
        -speed: int
        -listenOnly: bool
        -singleWire: bool
        -active: bool
        -canFD: bool
        -dataRate: int
        +setSpeed(int)
        +setListenOnly(bool)
        +setActive(bool)
        +setCanFD(bool)
        +setDataRate(int)
    }
    
    class "CANConnection" {
        +getBusSettings(int, CANBus&)
        +setBusSettings(int, CANBus)
    }
    
    "ConnectionWindow" --> "CANBus": configures
    "ConnectionWindow" --> "CANConnection": uses
```

The bus configuration includes:
- Bus speed (e.g., 125000, 250000, 500000, 1000000 bits/second)
- Listen-only mode toggle
- Bus enabled/disabled state
- CAN-FD support (for supported interfaces)
- CAN-FD data rate (for CAN-FD enabled buses)

When a user selects a connection from the list, the Bus Details panel updates to show the settings for the selected connection's buses. Changes are applied by clicking the "Save Bus Settings" button.

Sources: [connections/connectionwindow.cpp:384-447](), [connections/connectionwindow.cpp:354-382](), [connections/canbus.h:6-35]()

## Debug Console

The Connection Window includes an optional debug console that allows direct communication with the connected device. This is particularly useful for troubleshooting or accessing device-specific features.

The debug console provides:
- Text output from the device
- Ability to send hex or text commands to the device
- Clear button to reset the console display

To use the debug console:
1. Select a connection from the list
2. Check the "Enable Console" checkbox
3. View device output in the console area
4. Send commands using the input field and buttons

The console is implemented by connecting the `debugOutput` and `debugInput` signals/slots between the ConnectionWindow and the selected CANConnection.

Sources: [connections/connectionwindow.cpp:224-246](), [connections/connectionwindow.cpp:496-518]()

## Connection Order Management

The Connection Window allows changing the order of connections, which affects the bus numbering in SavvyCAN. The bus numbers are assigned sequentially based on the connection order.

Users can move connections up and down in the list using the arrow buttons on the right side of the connection list.

```mermaid
flowchart TD
    subgraph "Moving Connections"
        A["User clicks Up/Down button"] --> B["moveConnUp()/moveConnDown()"]
        B --> C["Get selected connection"]
        C --> D["Get adjacent connection"]
        D --> E["Replace positions in model"]
        E --> F["Update selection"]
    end
```

Sources: [connections/connectionwindow.cpp:613-637]()

## Network Discovery

The Connection Window includes automatic discovery for networked CAN devices:

1. GVRET-compatible devices - discovered via UDP broadcast on port 17222
2. Kayak/socketcand devices - discovered via UDP broadcast on port 42000

Discovered devices are added to dropdown lists when creating new connections of the corresponding types.

```mermaid
sequenceDiagram
    participant "Network Device" as ND
    participant "UDP Socket" as UDP
    participant "ConnectionWindow" as CW
    participant "Device Lists" as DL
    
    ND->>UDP: Broadcast presence
    UDP->>CW: readPendingDatagrams()
    CW->>DL: Add device if new
    Note over CW: Device available in NewConnectionDialog
```

Sources: [connections/connectionwindow.cpp:77-88](), [connections/connectionwindow.cpp:92-147]()

## Connection Window Lifecycle

The Connection Window is created as a dialog that can be opened from the main window. It handles saving and loading connections to/from persistent storage.

Key lifecycle events:
- `showEvent`: Called when the window is shown, loads settings and selects the first connection
- `closeEvent`: Called when the window is closed, saves settings
- `loadConnections`: Called to restore saved connections on startup
- `saveConnections`: Called to save connections when closing

The window also provides keyboard shortcuts, including F1 to access help.

Sources: [connections/connectionwindow.cpp:168-222](), [connections/connectionwindow.cpp:542-611]()

## Implementation Details

The Connection Window is implemented as a Qt dialog class (`QDialog`). Its UI is defined in `ui/connectionwindow.ui` and loaded in the constructor.

```mermaid
classDiagram
    class "QDialog" {
        <<base class>>
    }
    
    class "ConnectionWindow" {
        -ui: Ui::ConnectionWindow*
        -connModel: CANConnectionModel*
        -rxBroadcastGVRET: QUdpSocket*
        -rxBroadcastKayak: QUdpSocket*
        -remoteDeviceIPGVRET: QVector<QString>
        -remoteDeviceKayak: QVector<QString>
        +handleNewConn()
        +handleRemoveConn()
        +handleResetConn()
        +saveBusSettings()
        +populateBusDetails(int)
    }
    
    class "CANConnectionModel" {
        +add(CANConnection*)
        +remove(CANConnection*)
        +replace(int, CANConnection*)
        +getAtIdx(int): CANConnection*
        +refresh()
    }
    
    class "CANConManager" {
        <<singleton>>
        +getInstance(): CANConManager*
        +getConnections(): QList<CANConnection*>&
        +add(CANConnection*)
        +remove(CANConnection*)
    }
    
    QDialog <|-- "ConnectionWindow"
    "ConnectionWindow" --> "CANConnectionModel": owns
    "CANConnectionModel" --> "CANConManager": uses
```

Key relationships:
- ConnectionWindow uses CANConnectionModel to display connections
- CANConnectionModel interfaces with CANConManager to manage connections
- CANConManager maintains the actual list of CANConnection objects
- NewConnectionDialog is created when adding a new connection
- CanConFactory creates the appropriate CANConnection subclass based on type

Sources: [connections/connectionwindow.h:25-77](), [connections/connectionwindow.cpp:15-89](), [connections/canconnectionmodel.h:11-34]()

## Related Pages

- [Connection Manager](#3.1) - Details on the connection management system
- [Connection Types](#3.2) - Information on supported connection types
- [Main Window](#2.1) - The main application window that hosts the Connection Window
- [CAN Frame Model](#2.2) - How CAN frames are stored and processed

---

# Page: Data Persistence

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [canframemodel.cpp](canframemodel.cpp)
- [canframemodel.h](canframemodel.h)
- [config.h](config.h)
- [examples/CarBusAnalyzer.trc](examples/CarBusAnalyzer.trc)
- [framefileio.cpp](framefileio.cpp)
- [framefileio.h](framefileio.h)
- [mainsettingsdialog.cpp](mainsettingsdialog.cpp)
- [pcaplite.cpp](pcaplite.cpp)
- [pcaplite.h](pcaplite.h)
- [ui/mainsettingsdialog.ui](ui/mainsettingsdialog.ui)

</details>



This document describes how SavvyCAN manages the persistence of CAN data and application settings across sessions. It covers file formats, loading/saving mechanisms, memory management, and continuous logging capabilities. For detailed information about processing CAN frames in memory, see [CAN Frame Model](#2.2).

## Overview of Data Persistence in SavvyCAN

SavvyCAN provides multiple mechanisms for persisting data:

1. **CAN Frame File I/O**: Saving and loading CAN frames in various file formats
2. **In-Memory Frame Storage**: Managing CAN frames with CANFrameModel
3. **Continuous Logging**: Real-time capturing of CAN traffic to files
4. **Application Settings**: Saving preferences through QSettings

### Data Persistence Architecture

```mermaid
graph TD
    User[User] -->|"Loads/Saves"| UI[SavvyCAN UI]
    UI -->|"loadFrameFile()/saveFrameFile()"| FrameFileIO[FrameFileIO]
    UI -->|"Settings"| SettingsDialog[MainSettingsDialog]
    FrameFileIO -->|"insertFrames()"| CANFrameModel[CANFrameModel]
    FrameFileIO -->|"Read/Write"| FileSystem[File System]
    CANFrameModel -->|"Provides data to"| UIViews[UI Windows]
    SettingsDialog -->|"updateSettings()"| QSettings[QSettings]

    subgraph "File Format Handlers"
        Native["Native CSV Handler"]
        CRTD["CRTD Handler"]
        BLF["CANalyzer BLF Handler"]
        Others["Other Format Handlers"]
    end

    FrameFileIO -->|"Uses"| Native
    FrameFileIO -->|"Uses"| CRTD
    FrameFileIO -->|"Uses"| BLF
    FrameFileIO -->|"Uses"| Others
```

Sources: [framefileio.h](), [framefileio.cpp](), [canframemodel.h]()

## CAN Frame File I/O

SavvyCAN uses the `FrameFileIO` class to handle all operations related to loading and saving CAN frames from/to files. This class provides a comprehensive set of static methods for handling different file formats.

### Loading and Saving Process

```mermaid
flowchart TD
    Start[User Selects File Operation] --> LoadOrSave{"Load or Save?"}
    
    LoadOrSave -->|"Load"| LoadFile["FrameFileIO.loadFrameFile()"]
    LoadOrSave -->|"Save"| SaveFile["FrameFileIO.saveFrameFile()"]
    
    LoadFile --> ShowLoadDialog["Show File Dialog"]
    SaveFile --> ShowSaveDialog["Show File Dialog"]
    
    ShowLoadDialog --> UserSelectsLoadFile["User Selects File"]
    ShowSaveDialog --> UserSelectsSaveFile["User Selects File & Format"]
    
    UserSelectsLoadFile --> AutoDetect{"Autodetect Format?"}
    AutoDetect -->|"Yes"| DetectFormat["autoDetectLoadFile()"]
    AutoDetect -->|"No"| SpecificLoader["Use Selected Format Loader"]
    
    DetectFormat --> FormatDetected["Identify File Format"]
    FormatDetected --> LoadFrames["Load Frames with Appropriate Handler"]
    SpecificLoader --> LoadFrames
    
    LoadFrames --> AddToModel["Add Frames to CANFrameModel"]
    
    UserSelectsSaveFile --> SaveFrames["Save Frames with Selected Format Handler"]
    
    AddToModel --> UpdateUI["Update UI"]
    SaveFrames --> UpdateUI
```

Sources: [framefileio.cpp:161-265](), [framefileio.cpp:35-159]()

### Supported File Formats

SavvyCAN supports a wide range of file formats, making it compatible with many other CAN analysis tools:

| Format Type | File Extensions | Read | Write | Notes |
|-------------|----------------|:----:|:-----:|-------|
| GVRET Native CSV | .csv | ✓ | ✓ | SavvyCAN's default format |
| CRTD | .crt, .crtd | ✓ | ✓ | OVMS project format |
| Generic CSV | .csv | ✓ | ✓ | Simple ID/Data format |
| BusMaster Log | .log | ✓ | ✓ | |
| Microchip Log | .can, .log | ✓ | ✓ | |
| Vector Trace | .trace | ✓ | ✓ | |
| IXXAT MiniLog | .csv | ✓ | ✓ | |
| CAN-DO Log | .can, .avc, .evc, .qcc | ✓ | ✓ | |
| Vehicle Spy | .csv | ✓ | ✓ | |
| Candump/Kayak | .log | ✓ | ✓ | Linux candump format |
| CANDump Lawicel | .txt, .log | ✓ | | |
| PCAN Viewer | .trc | ✓ | | |
| Kvaser Log | .txt | ✓ | | Decimal and Hex formats |
| CANalyzer ASCII | .asc | ✓ | ✓ | |
| CANalyzer Binary | .blf | ✓ | | |
| CARBUS Analyzer | .trc | ✓ | ✓ | |
| CANHacker | .trc | ✓ | | |
| Cabana | .csv | ✓ | ✓ | |
| CANOpen Magic | .csv | ✓ | | |
| Tesla Autopilot | .can | ✓ | | |
| CLX000 | .txt | ✓ | | |
| CANServer Binary | .log | ✓ | | |
| Wireshark | .pcap, .pcapng | ✓ | | General and SocketCAN formats |

Sources: [framefileio.cpp:168-193](), [framefileio.cpp:42-56]()

### Format Auto-Detection

SavvyCAN can automatically detect the format of a file when loading. This is implemented in the `autoDetectLoadFile()` method, which attempts to identify the format by testing various format-specific detection methods:

```mermaid
flowchart TD
    Start["autoDetectLoadFile()"] --> TryBLF["Try Canalyzer BLF"]
    TryBLF -->|"Success"| LoadBLF["Load as BLF"]
    TryBLF -->|"Fail"| TryCSV["Try Native CSV"]
    
    TryCSV -->|"Success"| LoadCSV["Load as Native CSV"]
    TryCSV -->|"Fail"| TrySocketCAN["Try Wireshark SocketCAN"]
    
    TrySocketCAN -->|"Success"| LoadSocketCAN["Load as SocketCAN"]
    TrySocketCAN -->|"Fail"| TryWireshark["Try Wireshark"]
    
    TryWireshark -->|"Success"| LoadWireshark["Load as Wireshark"]
    TryWireshark -->|"Fail"| TryTesla["Try Tesla AP"]
    
    TryTesla -->|"Success"| LoadTesla["Load as Tesla AP"]
    TryTesla -->|"Fail"| TryNextFormat["Continue trying other formats..."]
    
    TryNextFormat -->|"Success with any format"| LoadSuccess["Load successful"]
    TryNextFormat -->|"All formats failed"| ShowError["Show error message"]
```

Sources: [framefileio.cpp:271-526]()

### Continuous Logging

SavvyCAN supports continuous logging of CAN frames to a file in its native format. This feature is implemented through four key methods:

- `openContinuousNative()`: Opens a file for continuous logging
- `writeContinuousNative()`: Writes frames to the log file
- `flushContinuousNative()`: Ensures buffered data is written to disk
- `closeContinuousNative()`: Finalizes and closes the log file

The continuous logging feature uses a static `QFile` member variable called `continuousFile` to maintain the file handle across multiple write operations.

Sources: [framefileio.h:99-103](), [framefileio.h:106]()

## In-Memory Frame Storage

The `CANFrameModel` class is responsible for storing and managing CAN frames in memory. It implements `QAbstractTableModel` to provide a model-view interface for Qt UI components.

### Key Components and Structure

```mermaid
classDiagram
    class CANFrameModel {
        -frames: QVector~CANFrame~
        -filteredFrames: QVector~CANFrame~
        -filters: QMap~int, bool~
        -busFilters: QMap~int, bool~
        -dbcHandler: DBCHandler*
        -mutex: QMutex
        -preallocSize: uint32_t
        +addFrame(CANFrame, bool)
        +addFrames(QVector~CANFrame~)
        +clearFrames()
        +insertFrames(QVector~CANFrame~)
        +setFilterState(unsigned int, bool)
        +setBusFilterState(unsigned int, bool)
        +setOverwriteMode(bool)
        +normalizeTiming()
        +sortByColumn(int)
    }
```

Sources: [canframemodel.h:27-104](), [canframemodel.cpp:10-864]()

### Memory Management

SavvyCAN pre-allocates memory for storing CAN frames to improve performance. The allocation size is configurable in the settings:

```cpp
// Pre-allocation based on system capability
if (QSysInfo::WordSize > 32)
{
    maxFramesDefault = 10000000; // 10 million frames for 64-bit systems
}
else
{
    maxFramesDefault = 2000000; // 2 million frames for 32-bit systems
}

// Reserve memory to prevent reallocation
frames.reserve(preallocSize);
filteredFrames.reserve(preallocSize);
```

When the frame buffer approaches capacity, older frames are removed to make room for new ones:

```cpp
if(frames.length() > frames.capacity() * 0.99)
{
    mutex.lock();
    frames.remove(0, (int)(frames.capacity() * 0.05));
    mutex.unlock();
}
```

Sources: [canframemodel.cpp:49-72](), [canframemodel.cpp:764-780]()

### Frame Filtering and Processing

The model maintains two collections of frames:
1. `frames`: All frames received
2. `filteredFrames`: Only frames that pass current filters

Filters are maintained as maps that associate frame IDs and bus numbers with boolean states:
- `filters`: Maps frame IDs to filter states
- `busFilters`: Maps bus numbers to filter states

The model supports two operational modes:
- **Normal mode**: All frames are stored independently
- **Overwrite mode**: Only the most recent frame for each ID/bus combination is displayed, with a count of occurrences

Sources: [canframemodel.h:87-88](), [canframemodel.cpp:190-196](), [canframemodel.cpp:345-398]()

## Application Settings

SavvyCAN uses Qt's `QSettings` framework to persist application settings between sessions. Settings are managed through the `MainSettingsDialog` class.

### Settings Categories

Settings are organized into several categories:

1. **Display Settings**
   - Hexadecimal or decimal display
   - Font size and type
   - Time format and display style

2. **Performance Settings**
   - Maximum frame pre-allocation
   - OpenGL acceleration for graphing

3. **Window Management**
   - Save/restore window positions
   - Save/restore CAN connections

4. **File and Format Settings**
   - Default directories
   - CSV format preferences
   - Bytes per line

5. **View-Specific Settings**
   - Flow view settings
   - Playback settings
   - Graph settings

Sources: [mainsettingsdialog.cpp:17-214](), [ui/mainsettingsdialog.ui:1-509]()

### Settings Storage and Retrieval

Settings are accessed using Qt's `QSettings` mechanism, which handles the platform-specific details of where and how settings are stored:

```cpp
QSettings settings;
// Store a setting
settings.setValue("Main/UseHex", ui->cbDisplayHex->isChecked());
// Retrieve a setting with default value
bool useHex = settings.value("Main/UseHex", true).toBool();
```

When settings are changed in the UI, the `updateSettings()` method is called to save all current values:

```cpp
void MainSettingsDialog::updateSettings()
{
    QSettings settings;
    // Save all settings from UI to persistent storage
    settings.setValue("Main/UseHex", ui->cbDisplayHex->isChecked());
    // ... other settings ...
    settings.sync();
    emit updatedSettings();
}
```

Sources: [mainsettingsdialog.cpp:176-214]()

## Integration with Other Components

The data persistence system integrates with several other components in SavvyCAN:

1. **MainWindow**: Initiates load/save operations and maintains the model
2. **Connection System**: Provides frames that are captured and need to be stored
3. **DBC System**: Assists in interpreting frames for display
4. **UI Views**: Display the persisted data in various formats

```mermaid
flowchart TD
    Connection[Connection System] -->|"Captured Frames"| MainWindow
    MainWindow -->|"addFrames()"| CANFrameModel
    
    User -->|"Load Request"| MainWindow
    MainWindow -->|"loadFrameFile()"| FrameFileIO
    FrameFileIO -->|"Process File"| FileSystem
    FrameFileIO -->|"insertFrames()"| CANFrameModel
    
    User -->|"Save Request"| MainWindow
    MainWindow -->|"saveFrameFile()"| FrameFileIO
    FrameFileIO -->|"getListReference()"| CANFrameModel
    FrameFileIO -->|"Write File"| FileSystem
    
    MainWindow -->|"Display Settings"| SettingsDialog
    SettingsDialog -->|"updateSettings()"| QSettings
    QSettings -->|"Apply Settings"| CANFrameModel
    
    CANFrameModel -->|"Frame Data"| UIViews[Various UI Views]
    DBCHandler -->|"Signal Interpretation"| CANFrameModel
```

Sources: [framefileio.cpp](), [canframemodel.cpp]()

## Summary

SavvyCAN's data persistence system provides flexible and robust mechanisms for storing and retrieving CAN data. Key features include:

1. Support for a wide range of file formats, enabling interoperability with other CAN tools
2. Efficient in-memory storage with filtering capabilities
3. Continuous logging for long-term data collection
4. Comprehensive settings persistence

These capabilities allow users to effectively work with CAN data across multiple sessions, share data with other tools, and customize the application to their specific needs.

Sources: [framefileio.h](), [framefileio.cpp](), [canframemodel.h](), [canframemodel.cpp](), [mainsettingsdialog.cpp]()

---

# Page: Frame File I/O

# Frame File I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/CarBusAnalyzer.trc](examples/CarBusAnalyzer.trc)
- [framefileio.cpp](framefileio.cpp)
- [framefileio.h](framefileio.h)
- [pcaplite.cpp](pcaplite.cpp)
- [pcaplite.h](pcaplite.h)

</details>



## Purpose and Scope

The Frame File I/O subsystem provides comprehensive functionality for loading and saving Controller Area Network (CAN) frames from and to various file formats. This system serves as a critical data persistence layer in SavvyCAN, enabling users to import, export, and analyze CAN data from different sources. This document details the supported file formats, loading/saving mechanisms, and file format detection capabilities.

## System Overview

The Frame File I/O subsystem is implemented as a collection of static methods in the `FrameFileIO` class, making it easily accessible throughout the application. It acts as a bridge between the stored CAN data (files) and the application's internal data structures.

```mermaid
flowchart TB
    subgraph "User Interface"
        MainWindow["MainWindow"]
        FileDialog["QFileDialog"]
    end
    
    subgraph "Frame File I/O"
        FrameFileIO["FrameFileIO"]
        LoadMethods["Load Methods"]
        SaveMethods["Save Methods"]
        DetectionMethods["Format Detection Methods"]
    end
    
    subgraph "Data Structures"
        CANFrameVector["QVector<CANFrame>"]
    end
    
    subgraph "External Files"
        CANFiles["CAN Log Files\n(Multiple Formats)"]
    end
    
    MainWindow -->|"Calls loadFrameFile()\nor saveFrameFile()"| FrameFileIO
    FrameFileIO -->|"Displays"| FileDialog
    FileDialog -->|"Returns selected\nfilename"| FrameFileIO
    FrameFileIO -->|"Uses"| LoadMethods
    FrameFileIO -->|"Uses"| SaveMethods
    FrameFileIO -->|"Uses"| DetectionMethods
    LoadMethods -->|"Populate"| CANFrameVector
    SaveMethods -->|"Read from"| CANFrameVector
    LoadMethods -->|"Read"| CANFiles
    SaveMethods -->|"Write"| CANFiles
    DetectionMethods -->|"Analyze"| CANFiles
```

Sources: [framefileio.h:18-29](), [framefileio.cpp:31-265]()

## Supported File Formats

The Frame File I/O system supports a wide variety of file formats, making SavvyCAN compatible with many CAN analysis tools and data sources.

### Supported Formats

| Format | Extension(s) | Load | Save | Description |
|--------|--------------|------|------|-------------|
| GVRET Logs | .csv | ✓ | ✓ | Native SavvyCAN format |
| CRTD Logs | .crt, .crtd | ✓ | ✓ | OVMS project format |
| Generic ID/Data CSV | .csv | ✓ | ✓ | Simple CSV with ID and data bytes |
| BusMaster Log | .log | ✓ | ✓ | Format from BusMaster tool |
| Microchip Log | .can, .log | ✓ | ✓ | Format from Microchip tools |
| Vector Trace | .trace | ✓ | ✓ | Vector CANalyzer format |
| IXXAT MiniLog | .csv | ✓ | ✓ | IXXAT format |
| CAN-DO Log | .can, .avc, .evc, .qcc | ✓ | ✓ | CAN-DO hardware format |
| Vehicle Spy | .csv | ✓ | ✓ | Intrepid Control Systems format |
| Candump/Kayak | .log | ✓ | ✓ | Linux SocketCAN format |
| CANDump Lawicel | .txt, .log | ✓ | ❌ | Lawicel format |
| PCAN Viewer | .trc | ✓ | ❌ | PEAK-System format |
| Kvaser Log | .txt | ✓ | ❌ | Kvaser format (Decimal and Hex) |
| CANalyzer ASCII | .asc | ✓ | ✓ | Vector CANalyzer ASCII format |
| CANalyzer Binary | .blf | ✓ | ❌ | Vector CANalyzer Binary format |
| CARBUS Analyzer | .trc | ✓ | ✓ | CARBUS Analyzer trace format |
| CANHacker | .trc | ✓ | ❌ | CANHacker format |
| Cabana Log | .csv | ✓ | ✓ | Cabana format |
| CANOpen Magic | .csv | ✓ | ❌ | CANOpen Magic format |
| Tesla Autopilot | .can | ✓ | ❌ | Tesla Autopilot snapshot format |
| CLX000 | .txt | ✓ | ❌ | CLX000 format |
| CANServer Binary | .log | ✓ | ❌ | CANServer Binary log format |
| Wireshark | .pcap, .pcapng | ✓ | ❌ | Wireshark capture format |
| Wireshark SocketCAN | .pcap | ✓ | ❌ | Wireshark SocketCAN format |

Sources: [framefileio.cpp:42-56](), [framefileio.cpp:168-193](), [framefileio.h:34-57](), [framefileio.h:86-98]()

## Class Architecture

The `FrameFileIO` class is the central component of the File I/O subsystem, providing methods for loading, saving, and detecting file formats.

```mermaid
classDiagram
    class FrameFileIO {
        +static QFile continuousFile
        +FrameFileIO()
        +static loadFrameFile(QString&, QVector<CANFrame>*) bool
        +static saveFrameFile(QString&, const QVector<CANFrame>*) bool
        +static autoDetectLoadFile(QString, QVector<CANFrame>*) bool
        +static loadXXXFile(QString, QVector<CANFrame>*) bool
        +static saveXXXFile(QString, const QVector<CANFrame>*) bool
        +static isXXXFile(QString) bool
        +static openContinuousNative() bool
        +static closeContinuousNative() bool
        +static writeContinuousNative(const QVector<CANFrame>*, int) bool
        +static flushContinuousNative() bool
    }

    class CANFrame {
        -uint32_t frameId
        -QByteArray payload
        -QCanBusFrame::TimeStamp timestamp
        -bool isReceived
        -bool extended
        -int bus
        +setFrameId(uint32_t)
        +setPayload(QByteArray)
        +setTimeStamp(QCanBusFrame::TimeStamp)
        +setExtendedFrameFormat(bool)
        +setFrameType(QCanBusFrame::FrameType)
    }
    
    FrameFileIO ..> CANFrame : "Uses"
```

Sources: [framefileio.h:18-107]()

## Loading Files

### Loading Process Flow

The loading process typically begins when a user initiates a file load operation from the main window. The application then displays a file selection dialog, processes the selected file, and populates the CANFrame vector.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant FrameFileIO as "FrameFileIO"
    participant FileDialog as "QFileDialog"
    participant FormatDetector as "Format Detector"
    participant FileParser as "File Parser"
    participant CANFrames as "QVector<CANFrame>"

    User->>MainWindow: Request to load file
    MainWindow->>FrameFileIO: Call loadFrameFile()
    FrameFileIO->>FileDialog: Display file dialog
    FileDialog->>User: Present file selection
    User->>FileDialog: Select file
    FileDialog->>FrameFileIO: Return selected file
    
    alt User selected "Autodetect"
        FrameFileIO->>FormatDetector: Call autoDetectLoadFile()
        FormatDetector->>FileParser: Try various format detectors
        FileParser->>CANFrames: Populate frames
    else User selected specific format
        FrameFileIO->>FileParser: Call specific format loader
        FileParser->>CANFrames: Populate frames
    end
    
    FrameFileIO->>MainWindow: Return success/failure
    MainWindow->>User: Display result
```

Sources: [framefileio.cpp:161-265](), [framefileio.cpp:271-526]()

### Format Auto-Detection

The auto-detection process is a key feature that allows users to load files without knowing their exact format. The `autoDetectLoadFile` method attempts to identify the format by trying different detection methods in a specific order.

```mermaid
flowchart TD
    Start["autoDetectLoadFile()"] --> TryBLF["Try Canalyzer BLF"]
    TryBLF -- Yes --> LoadBLF["Load as BLF"]
    TryBLF -- No --> TryCSV["Try Native CSV"]
    
    TryCSV -- Yes --> LoadCSV["Load as CSV"]
    TryCSV -- No --> TrySocketCAN["Try Wireshark SocketCAN"]
    
    TrySocketCAN -- Yes --> LoadSocketCAN["Load as SocketCAN"]
    TrySocketCAN -- No --> TryWireshark["Try Wireshark"]
    
    TryWireshark -- Yes --> LoadWireshark["Load as Wireshark"]
    TryWireshark -- No --> TryTesla["Try Tesla AP"]
    
    TryTesla -- Yes --> LoadTesla["Load as Tesla AP"]
    TryTesla -- No --> TryMoreFormats["Try more formats..."]
    
    TryMoreFormats --> Failed["Format detection failed"]
    
    LoadBLF --> Success["Return success"]
    LoadCSV --> Success
    LoadSocketCAN --> Success
    LoadWireshark --> Success
    LoadTesla --> Success
```

Sources: [framefileio.cpp:271-526]()

## Saving Files

### Saving Process Flow

The saving process allows users to store CAN frames in various formats. When initiated, a file dialog is presented to the user for selecting a location and format.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant FrameFileIO as "FrameFileIO"
    participant FileDialog as "QFileDialog"
    participant FileWriter as "File Writer"
    participant CANFrames as "QVector<CANFrame>"

    User->>MainWindow: Request to save file
    MainWindow->>FrameFileIO: Call saveFrameFile()
    FrameFileIO->>FileDialog: Display file dialog
    FileDialog->>User: Present format selection
    User->>FileDialog: Select format and location
    FileDialog->>FrameFileIO: Return selections
    
    FrameFileIO->>FileWriter: Call specific format writer
    FileWriter->>CANFrames: Read frame data
    FileWriter->>FileSystem: Write formatted data
    
    FrameFileIO->>MainWindow: Return success/failure
    MainWindow->>User: Display result
```

Sources: [framefileio.cpp:35-159]()

## Continuous Logging

The Frame File I/O system also supports continuous logging, which allows for ongoing recording of CAN traffic to a file.

```mermaid
flowchart LR
    subgraph "Continuous Logging Process"
        OpenFile["openContinuousNative()"]
        WriteFrames["writeContinuousNative()"]
        FlushFile["flushContinuousNative()"]
        CloseFile["closeContinuousNative()"]
    end
    
    OpenFile --> WriteFrames
    WriteFrames --> WriteFrames
    WriteFrames --> FlushFile
    FlushFile --> WriteFrames
    FlushFile --> CloseFile
```

Sources: [framefileio.h:100-103](), [framefileio.cpp:16]()

## Implementation Details

### Format Detection Methods

Format detection is implemented through a series of "is" methods that examine file contents to determine if they match a specific format's characteristics. These methods typically read a few lines from the file and look for identifying patterns.

For example, the CRTD file detection looks for lines containing specific tokens that match the expected format:

```
isMatch = false;
line = inFile->readLine().toUpper();
while (!inFile->atEnd() && lineCounter < 100) {
    lineCounter++;
    line = inFile->readLine().simplified();
    if (line.length() > 2) {
        QList<QByteArray> tokens = line.split(' ');
        if (tokens.length() > 2) {
            char firstChar = tokens[1].left(1)[0];
            if (firstChar >= '1' && firstChar <= '9') {
                tokens[1].remove(0,1);
                firstChar = tokens[1].left(1)[0];
            }
            if (firstChar == 'R' || firstChar == 'T') {
                if (tokens[1] == "R29" || tokens[1] == "T29") isMatch = true;
                if (tokens[1] == "R11" || tokens[1] == "T11") isMatch = true;
            }
        }
    }
}
```

Sources: [framefileio.cpp:654-702]()

### File Format Examples

#### CRTD Format

The CRTD format (from the OVMS project) uses timestamp, line type, ID, and data bytes.

Example:
```
1320745424.002 R11 402 FA 01 C3 A0 96 00 07 01
1320745424.015 R11 400 02 9E 01 80 AB 80 55 00
```

Sources: [framefileio.cpp:704-731]()

#### CARBUS Analyzer Format

The CARBUS Analyzer format includes a header line and timestamp in seconds with milliseconds.

Example:
```
@ TEXT @ 2 @ 64 @ 0 @ 591 @ 38782 @ 00:00:38.782 @
14,687 1 0004 4E0 8 24 00 00 00 00 00 00 00 00000000 $
```

Sources: [framefileio.cpp:839-921](), [examples/CarBusAnalyzer.trc:1-3]()

## Integration with SavvyCAN

The Frame File I/O subsystem integrates with the rest of SavvyCAN primarily through the main window, which acts as the controller for file operations. It also interacts with the CANFrameModel for data storage and management.

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        MainWindow["MainWindow"]
    end
    
    subgraph "Core Data Layer"
        FrameFileIO["FrameFileIO"]
        CANFrameModel["CANFrameModel"]
    end
    
    subgraph "Storage"
        Files["CAN Log Files"]
    end
    
    MainWindow -->|"loadFrameFile()\nsaveFrameFile()"| FrameFileIO
    FrameFileIO -->|"Read/Write"| Files
    MainWindow -->|"addFrames()"| CANFrameModel
    FrameFileIO -->|"Populate/Read\nQVector<CANFrame>"| CANFrameModel
```

Sources: [framefileio.h:18-29]()

## Summary

The Frame File I/O system in SavvyCAN provides a comprehensive solution for loading, saving, and detecting CAN frame data in various file formats. Its flexible architecture allows for easy addition of new formats and provides users with both automatic format detection and explicit format selection. The system serves as a critical bridge between external data sources and SavvyCAN's internal data structures, enabling extensive analysis capabilities across a wide range of CAN data sources.

---

# Page: DBC File Handling

# DBC File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbc/dbc_classes.cpp](dbc/dbc_classes.cpp)
- [dbc/dbc_classes.h](dbc/dbc_classes.h)
- [dbc/dbchandler.cpp](dbc/dbchandler.cpp)
- [dbc/dbchandler.h](dbc/dbchandler.h)
- [dbc/dbcloadsavewindow.cpp](dbc/dbcloadsavewindow.cpp)
- [dbc/dbcloadsavewindow.h](dbc/dbcloadsavewindow.h)
- [dbc/dbcmaineditor.cpp](dbc/dbcmaineditor.cpp)
- [dbc/dbcsignaleditor.cpp](dbc/dbcsignaleditor.cpp)
- [ui/dbcloadsavewindow.ui](ui/dbcloadsavewindow.ui)

</details>



## Overview

DBC (Database CAN) files are a standard format used to define the interpretation of CAN bus data. This page documents how SavvyCAN handles DBC files, including loading, saving, and using them to decode CAN messages. For information about editing DBC files through the user interface, see [DBC Editor UI](#5.2).

## DBC Architecture

The DBC handling system in SavvyCAN is built around several key components that work together to load, manage, and utilize CAN database files for decoding CAN messages.

```mermaid
classDiagram
    class DBCHandler {
        -static instance
        -loadedFiles: List~DBCFile~
        +getReference()
        +loadDBCFile()
        +saveDBCFile()
        +findMessage()
        +getFileCount()
    }
    
    class DBCFile {
        -fileName: QString
        -filePath: QString
        -assocBuses: int
        -isDirty: bool
        +dbc_nodes: List~DBC_NODE~
        +dbc_attributes: List~DBC_ATTRIBUTE~
        +messageHandler: DBCMessageHandler
        +loadFile()
        +saveFile()
        +findNodeByName()
    }
    
    class DBCMessageHandler {
        -messages: List~DBC_MESSAGE~
        -matchingCriteria: MatchingCriteria_t
        -filterLabelingEnabled: bool
        +findMsgByID()
        +addMessage()
        +removeMessage()
    }
    
    class DBCSignalHandler {
        -sigs: List~DBC_SIGNAL~
        +findSignalByName()
        +addSignal()
        +removeSignal()
    }
    
    class DBC_NODE {
        +name: QString
        +comment: QString
        +attributes: List~DBC_ATTRIBUTE_VALUE~
    }
    
    class DBC_MESSAGE {
        +ID: uint32_t
        +name: QString
        +len: unsigned int
        +sender: DBC_NODE*
        +sigHandler: DBCSignalHandler*
        +multiplexorSignal: DBC_SIGNAL*
    }
    
    class DBC_SIGNAL {
        +name: QString
        +startBit: int
        +signalSize: int
        +intelByteOrder: bool
        +valType: DBC_SIG_VAL_TYPE
        +factor: double
        +bias: double
        +isMultiplexor: bool
        +isMultiplexed: bool
        +processAsText()
        +processAsInt()
        +processAsDouble()
    }
    
    DBCHandler "1" o-- "*" DBCFile: manages
    DBCFile "1" -- "1" DBCMessageHandler: contains
    DBCFile "1" o-- "*" DBC_NODE: contains
    DBCMessageHandler "1" o-- "*" DBC_MESSAGE: contains
    DBC_MESSAGE "1" -- "1" DBCSignalHandler: contains
    DBCSignalHandler "1" o-- "*" DBC_SIGNAL: contains
    DBC_MESSAGE --> DBC_NODE: sender
    DBC_MESSAGE --> DBC_SIGNAL: multiplexorSignal
    DBC_SIGNAL --> DBC_SIGNAL: multiplexParent
```

**DBC Class Hierarchy**

Sources: [dbc/dbchandler.h:14-143](), [dbc/dbc_classes.h:10-175]()

The system is organized as follows:

1. **DBCHandler** - Singleton that manages all loaded DBC files
2. **DBCFile** - Represents a single DBC file with its content
3. **DBCMessageHandler** - Manages messages within a DBC file
4. **DBCSignalHandler** - Manages signals within a message
5. **Data classes** (DBC_NODE, DBC_MESSAGE, DBC_SIGNAL) - Represent the actual CAN entities

## DBC File Loading and Management

SavvyCAN provides a comprehensive interface for loading, managing, and saving DBC files through the DBCLoadSaveWindow.

```mermaid
sequenceDiagram
    participant User
    participant DW as "DBCLoadSaveWindow"
    participant DH as "DBCHandler"
    participant DF as "DBCFile"
    
    User->>DW: "Load DBC file"
    DW->>DH: loadDBCFile(filename)
    DH->>DF: new DBCFile()
    DH->>DF: loadFile(filename)
    DF-->>DF: Parse file content
    Note over DF: Parse nodes, messages, signals, attributes
    DF-->>DH: Return loaded file
    DH-->>DW: Return file reference
    DW->>DW: Update file list
    DW->>User: Display loaded file
    
    User->>DW: "Save DBC file"
    DW->>DH: saveDBCFile(index)
    DH->>DF: saveFile(filename)
    DF-->>DF: Format data to DBC syntax
    DF-->>DH: Return success/failure
    DH-->>DW: Return result
    DW->>User: Display result
```

**DBC File Loading Process**

Sources: [dbc/dbcloadsavewindow.cpp:155-222](), [dbc/dbchandler.cpp:909-1118]()

DBCHandler supports loading several types of files:
- Traditional DBC files (.dbc)
- Tesla JSON format (.json)
- CSV signal definitions (.csv)

When a file is loaded, it is parsed line by line, interpreting:
- Nodes (BU_ lines)
- Messages (BO_ lines)
- Signals (SG_ lines)
- Value tables (VAL_ lines)
- Attributes (BA_DEF_ lines)
- Comments (CM_ lines)

## DBC Components

### Nodes

Nodes represent ECUs (Electronic Control Units) on the CAN bus. Each node may send multiple messages.

```cpp
class DBC_NODE {
    QString name;         // Node identifier
    QString comment;      // Optional description
    QString sourceFileName; // Source DBC file
    QList<DBC_ATTRIBUTE_VALUE> attributes; // Node-specific attributes
    // Methods to find attributes
};
```

Sources: [dbc/dbc_classes.h:69-84]()

### Messages

Messages represent specific CAN IDs that can be transmitted on the bus.

```cpp
class DBC_MESSAGE {
    uint32_t ID;          // CAN ID
    bool extendedID;      // Standard (11-bit) or Extended (29-bit)
    QString name;         // Message name
    QString comment;      // Optional description
    unsigned int len;     // Data length (bytes)
    DBC_NODE *sender;     // Node that sends this message
    DBCSignalHandler *sigHandler; // Manages signals in this message
    DBC_SIGNAL* multiplexorSignal; // For multiplexed messages
    // Methods to find attributes, etc.
};
```

Sources: [dbc/dbc_classes.h:151-175]()

### Signals

Signals are individual data values within a message. They can be of different types and sizes.

```mermaid
graph TD
    subgraph "DBC Signal Structure"
        SigDef["Signal Definition"]
        SigDef --> Name["Name"]
        SigDef --> Position["Position (startBit, signalSize)"]
        SigDef --> ByteOrder["Byte Order (Intel/Motorola)"]
        SigDef --> DataType["Data Type
        (Unsigned/Signed Int, Float, String)"]
        SigDef --> Conversion["Conversion (factor, bias)"]
        SigDef --> Range["Range (min, max)"]
        SigDef --> Units["Units"]
        SigDef --> Multiplex["Multiplexing
        (if applicable)"]
        SigDef --> ValueTables["Value Tables
        (enumerated values)"]
    end
```

**Signal Structure**

Sources: [dbc/dbc_classes.h:89-147]()

Key signal attributes:
- **Name**: Unique identifier within the message
- **Position**: Start bit and signal size (in bits)
- **Byte Order**: Intel (little-endian) or Motorola (big-endian)
- **Data Type**: Unsigned/signed integers, single/double precision floats, or strings
- **Conversion**: Raw value is processed as `(raw_value * factor) + bias`
- **Range**: Minimum and maximum valid values
- **Multiplexing**: Signals can be multiplexed based on the value of a multiplexor signal

## Message Matching and Signal Decoding

When decoding CAN frames, SavvyCAN can use different matching criteria to find the appropriate DBC message:

```mermaid
flowchart TD
    Start["Receive CAN Frame"] --> Match{"Match Type?"}
    Match -->|"EXACT"| ExactMatch["Match Frame ID exactly"]
    Match -->|"J1939"| J1939Match["Match based on J1939 PGN
    (Parameter Group Number)"]
    Match -->|"GMLAN"| GMLANMatch["Match based on GMLAN
    Arbitration ID bits 14-26"]
    
    ExactMatch --> Found{"Message Found?"}
    J1939Match --> Found
    GMLANMatch --> Found
    
    Found -->|"Yes"| DecodeSignals["Decode Signals"]
    Found -->|"No"| End["Unknown Message"]
    
    DecodeSignals --> CheckMultiplex{"Is Multiplexed?"}
    CheckMultiplex -->|"No"| ProcessAll["Process All Signals"]
    CheckMultiplex -->|"Yes"| ReadMux["Read Multiplexor Value"]
    ReadMux --> SelectSigs["Select Matching Signals"]
    SelectSigs --> ProcessSelected["Process Selected Signals"]
    
    ProcessAll --> End2["Return Decoded Values"]
    ProcessSelected --> End2
```

**Message Matching and Signal Decoding Process**

Sources: [dbc/dbchandler.h:8-13](), [dbc/dbchandler.cpp:105-142]()

### Signal Processing

Signals are processed based on their data type:

1. **Integers**: Extract bits, apply byte order, convert to integer, apply factor and bias
2. **Floats**: Similar to integers, but with additional type conversion
3. **Strings**: Extract bytes directly from the message

For multiplexed signals, the multiplexor signal is processed first to determine which other signals should be processed.

Sources: [dbc/dbc_classes.cpp:226-423]()

## Signal Multiplexing

Multiplexing allows a single CAN message to contain different signals based on the value of a multiplexor signal.

```mermaid
graph TD
    subgraph "Multiplexed Message Structure"
        M["Message (e.g., ID: 0x100)"]
        M --> MS["Multiplexor Signal (e.g., Mode)"]
        M --> S1["Signals for Mode=1"]
        M --> S2["Signals for Mode=2"]
        M --> S3["Signals for Mode=3"]
        
        MS -->|"Value=1"| S1
        MS -->|"Value=2"| S2
        MS -->|"Value=3"| S3
    end
```

**Multiplexed Message Structure**

Sources: [dbc/dbc_classes.cpp:15-196]()

SavvyCAN supports three types of multiplexing:
1. **Regular Multiplexor**: A signal that determines which other signals are present
2. **Multiplexed Signal**: A signal only present when the multiplexor has specific values
3. **Extended Multiplexor**: A multiplexed signal that also acts as a multiplexor for other signals

Multiplexing can use simple values or ranges (e.g., "5-7" means the signal is present when the multiplexor value is 5, 6, or 7).

## DBC File Association with Buses

Each DBC file can be associated with a specific CAN bus:
- `-1`: All buses
- `0`: First bus
- `1`: Second bus
- etc.

This association determines which CAN frames will be decoded using that DBC file.

Sources: [dbc/dbchandler.cpp:405-417](), [dbc/dbcloadsavewindow.cpp:331-343]()

## Conclusion

The DBC handling system in SavvyCAN provides a comprehensive solution for loading, managing, and utilizing CAN database files to decode CAN messages. Through the class hierarchy of DBCHandler, DBCFile, and other related classes, the system parses and represents the complex data structures found in DBC files, making them available for message decoding and editing.

The system supports advanced features like different matching criteria (EXACT, J1939, GMLAN), signal multiplexing, and various data types, making it suitable for a wide range of automotive and industrial CAN networks.

---

# Page: DBC Handler

# DBC Handler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbc/dbc_classes.cpp](dbc/dbc_classes.cpp)
- [dbc/dbc_classes.h](dbc/dbc_classes.h)
- [dbc/dbchandler.cpp](dbc/dbchandler.cpp)
- [dbc/dbchandler.h](dbc/dbchandler.h)
- [dbc/dbcmaineditor.cpp](dbc/dbcmaineditor.cpp)
- [dbc/dbcsignaleditor.cpp](dbc/dbcsignaleditor.cpp)

</details>



The DBC Handler is a core component of SavvyCAN responsible for managing DBC (Database CAN) files and using them to decode CAN messages. This document describes the architecture, functionality, and usage of the DBC Handler system. For information about the DBC editing user interface, see [DBC Editor UI](#5.2).

## Overview

DBC files provide a standardized format for describing CAN networks, allowing SavvyCAN to interpret raw CAN data. The DBC Handler loads these files, manages their contents, and provides methods to decode CAN frames into human-readable values based on the signal definitions in the DBC files.

```mermaid
flowchart TD
    subgraph "DBC Handler System"
        DBCHandler["DBCHandler (Singleton)"]
        DBCFile["DBCFile"]
        DBCMessageHandler["DBCMessageHandler"]
        DBCSignalHandler["DBCSignalHandler"]
    end
    
    CAN["CAN Frames"] -->|"Decode using"| DBCHandler
    DBCFileSystem["DBC Files (.dbc)"] -->|"Load"| DBCHandler
    DBCHandler -->|"Manages"| DBCFile
    DBCFile -->|"Contains"| DBCMessageHandler
    DBCFile -->|"Contains"| Nodes["Nodes (ECUs)"]
    DBCFile -->|"Contains"| Attributes["Attributes"]
    DBCMessageHandler -->|"Contains"| Messages["Messages"]
    Messages -->|"Contains"| DBCSignalHandler
    DBCSignalHandler -->|"Contains"| Signals["Signals"]
    DBCHandler -->|"Provides Decoded Data"| UI["SavvyCAN UI"]
```

**DBC Handler System Overview**

Sources: [dbc/dbchandler.h:114-143](), [dbc/dbchandler.cpp:17-17]()

## Class Hierarchy

The DBC Handler system is organized into several interrelated classes that represent different aspects of CAN network descriptions.

```mermaid
classDiagram
    class DBCHandler {
        -loadedFiles: List~DBCFile~
        -instance: DBCHandler*
        +getReference(): DBCHandler*
        +loadDBCFile(filename: QString): DBCFile*
        +findMessage(frame: CANFrame): DBC_MESSAGE*
        +getFileCount(): int
    }
    
    class DBCFile {
        -fileName: QString
        -filePath: QString
        -isDirty: bool
        +messageHandler: DBCMessageHandler*
        +dbc_nodes: List~DBC_NODE~
        +dbc_attributes: List~DBC_ATTRIBUTE~
        +loadFile(filename: QString): bool
        +saveFile(filename: QString): bool
        +findNodeByName(name: QString): DBC_NODE*
    }
    
    class DBCMessageHandler {
        -messages: List~DBC_MESSAGE~
        -matchingCriteria: MatchingCriteria_t
        +findMsgByID(id: uint32_t): DBC_MESSAGE*
        +addMessage(msg: DBC_MESSAGE): bool
        +removeMessage(ID: uint32_t): bool
    }
    
    class DBCSignalHandler {
        -sigs: List~DBC_SIGNAL~
        +findSignalByName(name: QString): DBC_SIGNAL*
        +addSignal(sig: DBC_SIGNAL): bool
        +removeSignal(name: QString): bool
    }
    
    class DBC_NODE {
        +name: QString
        +comment: QString
        +attributes: List~DBC_ATTRIBUTE_VALUE~
        +findAttrValByName(name: QString): DBC_ATTRIBUTE_VALUE*
    }
    
    class DBC_MESSAGE {
        +ID: uint32_t
        +name: QString
        +len: unsigned int
        +sender: DBC_NODE*
        +sigHandler: DBCSignalHandler*
        +multiplexorSignal: DBC_SIGNAL*
        +findAttrValByName(name: QString): DBC_ATTRIBUTE_VALUE*
    }
    
    class DBC_SIGNAL {
        +name: QString
        +startBit: int
        +signalSize: int
        +intelByteOrder: bool
        +valType: DBC_SIG_VAL_TYPE
        +factor: double
        +bias: double
        +receiver: DBC_NODE*
        +processAsText(frame: CANFrame, outString: QString): bool
        +isSignalInMessage(frame: CANFrame): bool
    }
    
    DBCHandler "1" --> "*" DBCFile: manages
    DBCFile "1" --> "1" DBCMessageHandler: contains
    DBCFile "1" --> "*" DBC_NODE: contains
    DBCFile "1" --> "*" DBC_ATTRIBUTE: contains
    DBCMessageHandler "1" --> "*" DBC_MESSAGE: contains
    DBC_MESSAGE "1" --> "1" DBCSignalHandler: contains
    DBC_MESSAGE --> "1" DBC_NODE: sender
    DBCSignalHandler "1" --> "*" DBC_SIGNAL: contains
    DBC_SIGNAL --> "1" DBC_NODE: receiver
    DBC_SIGNAL --> "1" DBC_MESSAGE: parentMessage
    DBC_SIGNAL --> "0..1" DBC_SIGNAL: multiplexParent
    DBC_SIGNAL "1" --> "*" DBC_SIGNAL: multiplexedChildren
```

**DBC Handler Class Hierarchy**

Sources: [dbc/dbchandler.h:20-143](), [dbc/dbc_classes.h:18-175]()

## Key Components

### DBCHandler

The `DBCHandler` is implemented as a singleton that centralizes access to all loaded DBC files. It provides methods to load, save, and manage DBC files as well as to find messages that match specific CAN frames.

```
// Get the singleton instance
DBCHandler* handler = DBCHandler::getReference();

// Load a DBC file
DBCFile* file = handler->loadDBCFile("my_file.dbc");

// Find a message matching a CAN frame
DBC_MESSAGE* msg = handler->findMessage(frame);
```

Sources: [dbc/dbchandler.h:114-143](), [dbc/dbchandler.cpp:17-17]()

### DBCFile

The `DBCFile` class represents a loaded DBC file and contains all the nodes, messages, and attributes defined in that file. It provides methods for loading and saving DBC files as well as for finding nodes, messages, and attributes within the file.

The class maintains:
- A list of nodes (ECUs)
- A list of attributes
- A `messageHandler` for managing messages
- File metadata like filename and associated bus

Sources: [dbc/dbchandler.h:68-112](), [dbc/dbchandler.cpp:297-467]()

### DBCMessageHandler

The `DBCMessageHandler` manages the list of messages within a DBC file. It provides methods to add, remove, and find messages by ID, index, or name. It also supports different matching criteria for finding messages:

- `EXACT` - Match exact CAN ID
- `J1939` - Use J1939 protocol matching rules
- `GMLAN` - Use GMLAN protocol matching rules

Sources: [dbc/dbchandler.h:38-64](), [dbc/dbchandler.cpp:100-295]()

### DBCSignalHandler

The `DBCSignalHandler` manages the list of signals within a message. It provides methods to add, remove, and find signals by name or index.

Sources: [dbc/dbchandler.h:20-36](), [dbc/dbchandler.cpp:19-98]()

### Core DBC Classes

#### DBC_NODE

Represents an Electronic Control Unit (ECU) or a device on the CAN network. Nodes can be senders or receivers of messages.

Sources: [dbc/dbc_classes.h:69-84](), [dbc/dbc_classes.cpp:464-483]()

#### DBC_MESSAGE

Represents a CAN message with a specific ID. Each message contains a list of signals and has a sender node. Messages can also have attributes and comments.

Sources: [dbc/dbc_classes.h:151-175](), [dbc/dbc_classes.cpp:6-13](), [dbc/dbc_classes.cpp:445-463]()

#### DBC_SIGNAL

Represents a specific piece of data within a CAN message. Signals have properties like start bit, size, byte order, scaling factor, and offset (bias). The class provides methods to extract and interpret the signal's value from a CAN frame.

Sources: [dbc/dbc_classes.h:89-147](), [dbc/dbc_classes.cpp:15-443]()

## DBC File Loading Process

When a DBC file is loaded, it goes through a parsing process to create the corresponding data structures in memory.

```mermaid
sequenceDiagram
    participant U as "User/MainWindow"
    participant H as "DBCHandler"
    participant F as "DBCFile"
    participant MH as "DBCMessageHandler"
    participant SH as "DBCSignalHandler"
    
    U->>H: loadDBCFile(filename)
    H->>F: create new DBCFile
    H->>F: loadFile(filename)
    activate F
    F->>F: open file
    F->>F: create default node (Vector__XXX)
    
    loop For each line in file
        alt BO_ line (message)
            F->>F: parseMessageLine()
            F->>MH: addMessage(msg)
        else SG_ line (signal)
            F->>F: parseSignalLine()
            F->>SH: addSignal(sig)
        else BU_ line (nodes)
            F->>F: parse nodes
            F->>F: add nodes to dbc_nodes
        else CM_ line (comments)
            F->>F: parse and add comments
        else VAL_ line (value tables)
            F->>F: parseValueLine()
        else BA_DEF_ line (attribute definitions)
            F->>F: parseAttribute()
        else BA_ line (attribute values)
            F->>F: parseAttributeLine()
        else SG_MUL_VAL_ line (multiplexed signals)
            F->>F: parseSignalMultiplexValueLine()
        end
    end
    
    F->>F: clearDirtyFlag()
    F-->>H: return success/failure
    deactivate F
    H-->>U: return DBCFile pointer
```

**DBC File Loading Sequence**

Sources: [dbc/dbchandler.cpp:909-1120]()

## Message Decoding Process

When SavvyCAN needs to decode a CAN frame using DBC information, it follows this process:

```mermaid
flowchart TD
    Start["Receive CAN Frame"] --> FindMessage["Find matching DBC_MESSAGE"]
    FindMessage --> MessageFound{"Message found?"}
    MessageFound -->|"No"| End["Return raw data"]
    MessageFound -->|"Yes"| CheckMultiplex{"Has multiplexor?"}
    
    CheckMultiplex -->|"No"| ProcessAllSignals["Process all signals"]
    CheckMultiplex -->|"Yes"| GetMultiplexValue["Extract multiplexor value"]
    GetMultiplexValue --> FindRelevantSignals["Find signals for this multiplex value"]
    FindRelevantSignals --> ProcessRelevantSignals["Process relevant signals"]
    
    ProcessAllSignals --> BuildOutput["Build decoded output"]
    ProcessRelevantSignals --> BuildOutput
    BuildOutput --> End
    
    subgraph "Signal Processing"
        ExtractBits["Extract raw bits according to startBit and signalSize"]
        ApplyByteOrder["Apply Intel/Motorola byte order"]
        ConvertType["Convert to appropriate data type (int, float, etc.)"]
        ApplyScaling["Apply factor and bias"]
        CheckValueTable["Check for value table entries"]
    end
    
    ProcessAllSignals --> ExtractBits
    ProcessRelevantSignals --> ExtractBits
    ExtractBits --> ApplyByteOrder
    ApplyByteOrder --> ConvertType
    ConvertType --> ApplyScaling
    ApplyScaling --> CheckValueTable
    CheckValueTable --> BuildOutput
```

**Message Decoding Process**

Sources: [dbc/dbc_classes.cpp:227-327](), [dbc/dbc_classes.cpp:335-360](), [dbc/dbc_classes.cpp:367-423]()

## Signal Bit Representation

An important aspect of the DBC system is how it represents signal bits within CAN messages. SavvyCAN supports both Intel (little endian) and Motorola (big endian) formats:

```mermaid
graph TD
    subgraph "Byte and Bit Representation"
        direction TB
        subgraph "Byte 0"
            B00["7"] --- B01["6"]
            B01 --- B02["5"] 
            B02 --- B03["4"]
            B03 --- B04["3"]
            B04 --- B05["2"]
            B05 --- B06["1"]
            B06 --- B07["0"]
        end
        
        subgraph "Byte 1"
            B10["15"] --- B11["14"]
            B11 --- B12["13"]
            B12 --- B13["12"]
            B13 --- B14["11"]
            B14 --- B15["10"]
            B15 --- B16["9"]
            B16 --- B17["8"]
        end
        
        subgraph "Byte 2"
            B20["23"] --- B21["22"]
            B21 --- B22["21"]
            B22 --- B23["20"]
            B23 --- B24["19"]
            B24 --- B25["18"]
            B25 --- B26["17"]
            B26 --- B27["16"]
        end
        
        subgraph "Byte 3"
            B30["31"] --- B31["30"]
            B31 --- B32["29"]
            B32 --- B33["28"]
            B33 --- B34["27"]
            B34 --- B35["26"]
            B35 --- B36["25"]
            B36 --- B37["24"]
        end
    end
```

**Bit Numbering for CAN Messages**

For Intel (little endian) format:
- Start at the specified start bit
- Count up sequentially through bits
- Each bit's value is 2^position (bit 0 = 1, bit 1 = 2, bit 2 = 4, etc.)

For Motorola (big endian) format:
- Start at the specified start bit
- Count backward within the current byte
- If you reach the start of a byte, move to the next byte up
- Each bit's value is reversed (highest bit in sequence = 1, next bit = 2, etc.)

Sources: [dbc/dbc_classes.cpp:198-226](), [dbc/dbcsignaleditor.cpp:695-722]()

## Signal Types and Processing

The DBC Handler supports various signal types:

| Type | Description | Implementation |
|------|-------------|----------------|
| UNSIGNED_INT | Unsigned integer value | Standard bit extraction with optional scaling |
| SIGNED_INT | Signed integer value | Bit extraction with sign extension and optional scaling |
| SP_FLOAT | Single precision (32-bit) float | Extracts 32 bits and interprets as IEEE float |
| DP_FLOAT | Double precision (64-bit) float | Extracts 64 bits and interprets as IEEE double |
| STRING | Text string | Extracts sequential bytes and interprets as ASCII |

The system also supports value tables (enumerations) that map numeric values to descriptive strings.

Sources: [dbc/dbc_classes.h:18-25](), [dbc/dbc_classes.cpp:227-327]()

## Multiplexing Support

DBC Handler supports signal multiplexing, which allows a single CAN message to contain different sets of signals based on a "multiplexor" value:

- **Multiplexor Signal**: A special signal that indicates which other signals are present
- **Multiplexed Signals**: Signals that are only valid for specific multiplexor values
- **Extended Multiplexing**: Signals that are both multiplexors and multiplexed

```mermaid
flowchart TD
    Message["CAN Message"] --> Multiplexor["Multiplexor Signal (Mode)"]
    Message --> OtherSignals["Always-present Signals"]
    
    Multiplexor -->|"Mode = 1"| SignalsForMode1["Signals for Mode 1"]
    Multiplexor -->|"Mode = 2"| SignalsForMode2["Signals for Mode 2"]
    Multiplexor -->|"Mode = 3"| SignalsForMode3["Signals for Mode 3"]
    
    SignalsForMode2 -->|"Contains SubMode"| SubMultiplexor["Sub-Multiplexor"]
    SubMultiplexor -->|"SubMode = 1"| SubSignals1["Sub-signals for SubMode 1"]
    SubMultiplexor -->|"SubMode = 2"| SubSignals2["Sub-signals for SubMode 2"]
```

**Signal Multiplexing Hierarchy**

Sources: [dbc/dbc_classes.cpp:26-83](), [dbc/dbc_classes.cpp:142-158](), [dbc/dbc_classes.cpp:161-196]()

## Integration with the Rest of SavvyCAN

The DBC Handler integrates with other SavvyCAN components in the following ways:

1. **MainWindow** accesses the DBC Handler to decode CAN frames for display
2. **DBCEditor** provides a UI for viewing and editing DBC files
3. **DBCSignalEditor** allows editing of individual signals
4. **GraphingWindow** uses the DBC Handler to decode signals for plotting
5. **FrameInfoWindow** uses the DBC Handler to show decoded signal values

```mermaid
flowchart TD
    CANBus["CAN Bus"] -->|"Raw CAN Frames"| SavvyCAN["SavvyCAN"]
    
    subgraph SavvyCAN
        MainWindow["MainWindow"]
        CANFrameModel["CANFrameModel"]
        DBCHandler["DBCHandler"]
        DBCEditor["DBC Editor UI"]
        GraphWindow["Graphing Window"]
        InfoWindow["Frame Info Window"]
        
        MainWindow -->|"Uses"| DBCHandler
        DBCEditor -->|"Edits"| DBCHandler
        GraphWindow -->|"Gets decoded signals from"| DBCHandler
        InfoWindow -->|"Gets decoded messages from"| DBCHandler
        CANFrameModel -->|"Provides frames to"| DBCHandler
    end
    
    DBCFiles["DBC Files"] -->|"Load/Save"| DBCHandler
```

**DBC Handler Integration**

Sources: [dbc/dbcmaineditor.cpp:21-21](), [dbc/dbcsignaleditor.cpp:20-20]()

## Performance Considerations

The DBC Handler includes several optimizations for efficient operation:

1. **Message matching** - Uses matching criteria to efficiently find the right message definition
2. **Caching** - Stores the last decoded value for each signal
3. **Multiple processing methods** - Provides specialized methods for different output types:
   - `processAsText()` - For human-readable output
   - `processAsInt()` - For fast integer processing
   - `processAsDouble()` - For numeric values in floating point

These optimizations are particularly important when dealing with high-volume CAN traffic where decoding performance is critical.

Sources: [dbc/dbc_classes.cpp:335-360](), [dbc/dbc_classes.cpp:367-423]()

## Conclusion

The DBC Handler is a core component of SavvyCAN that enables the interpretation of raw CAN data through standardized DBC files. It provides a comprehensive system for loading, managing, and using DBC files to decode CAN messages into human-readable form. The system supports advanced features like signal multiplexing, various data types, and different byte ordering schemes, making it a powerful tool for CAN bus analysis.

---

# Page: DBC Editor UI

# DBC Editor UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbc/dbc_classes.cpp](dbc/dbc_classes.cpp)
- [dbc/dbc_classes.h](dbc/dbc_classes.h)
- [dbc/dbchandler.cpp](dbc/dbchandler.cpp)
- [dbc/dbchandler.h](dbc/dbchandler.h)
- [dbc/dbcloadsavewindow.cpp](dbc/dbcloadsavewindow.cpp)
- [dbc/dbcloadsavewindow.h](dbc/dbcloadsavewindow.h)
- [dbc/dbcmaineditor.cpp](dbc/dbcmaineditor.cpp)
- [dbc/dbcsignaleditor.cpp](dbc/dbcsignaleditor.cpp)
- [ui/dbcloadsavewindow.ui](ui/dbcloadsavewindow.ui)

</details>



The DBC Editor UI provides an interface for viewing, creating, and editing DBC (CAN database) files within SavvyCAN. It allows users to manage the definitions of CAN messages and signals, which provide meaning to the raw CAN data captured in the application. This page covers the user interface components of the DBC editor system, their relationships, and how to use them effectively. For information about the underlying DBC handler that processes and interprets CAN data using DBC definitions, see [DBC Handler](#5.1).

## Overview of DBC Editor Components

The DBC Editor system consists of several UI components that work together:

```mermaid
graph TD
    subgraph "DBC Management UI"
        LoadSaveWindow["DBCLoadSaveWindow<br>File Management UI"]
    end
    
    subgraph "Main DBC Editor"
        MainEditor["DBCMainEditor<br>Hierarchical Tree View"]
        NodeEditor["DBCNodeEditor"]
        MessageEditor["DBCMessageEditor"]
        SignalEditor["DBCSignalEditor"]
        NodeRebaseEditor["DBCNodeRebaseEditor"]
        NodeDuplicateEditor["DBCNodeDuplicateEditor"]
    end
    
    LoadSaveWindow -- "Edit DBC" --> MainEditor
    MainEditor -- "Edit Node" --> NodeEditor
    MainEditor -- "Edit Message" --> MessageEditor
    MainEditor -- "Edit Signal" --> SignalEditor
    MainEditor -- "Rebase Messages" --> NodeRebaseEditor
    MainEditor -- "Duplicate Node" --> NodeDuplicateEditor
    
    DBCHandler["DBCHandler<br>(Singleton Manager)"]
    
    LoadSaveWindow -- "Load/Save/Manage" --> DBCHandler
    MainEditor -- "Read/Update" --> DBCHandler
    NodeEditor -- "Read/Update" --> DBCHandler
    MessageEditor -- "Read/Update" --> DBCHandler
    SignalEditor -- "Read/Update" --> DBCHandler
```

**Diagram: DBC Editor Component Relationships**

Sources: [dbc/dbcmaineditor.cpp:12-73](), [dbc/dbcloadsavewindow.cpp:10-77](), [dbc/dbcsignaleditor.cpp:12-73]()

## Accessing the DBC Editor

The DBC editor system can be accessed through:

1. **DBC Manager Window**: The entry point for loading, saving, and managing DBC files
2. **Main Editor**: For editing the structure of the DBC file and its contents
3. **Component Editors**: For detailed editing of nodes, messages, and signals

```mermaid
sequenceDiagram
    participant User
    participant Manager as "DBC Manager Window"
    participant MainEditor as "DBC Main Editor"
    participant ComponentEditor as "Component Editors<br>(Node/Message/Signal)"
    
    User->>Manager: Open DBC Manager
    User->>Manager: Load DBC file
    User->>Manager: Select file & click Edit
    Manager->>MainEditor: Open editor with selected file
    User->>MainEditor: Double-click tree item
    
    alt Node selected
        MainEditor->>ComponentEditor: Open Node Editor
    else Message selected
        MainEditor->>ComponentEditor: Open Message Editor
    else Signal selected
        MainEditor->>ComponentEditor: Open Signal Editor
    end
    
    ComponentEditor-->>MainEditor: Update tree after edit
    MainEditor-->>Manager: Update file status
```

**Diagram: DBC Editor Navigation Flow**

Sources: [dbc/dbcmaineditor.cpp:257-313](), [dbc/dbcloadsavewindow.cpp:275-294]()

## DBC File Management UI

The DBC File Management window (DBCLoadSaveWindow) allows users to:

- Load DBC files from disk
- Save modified DBC files
- Create new blank DBC files
- Remove DBC files from the application
- Adjust the order of DBC files (priority for message matching)
- Configure file properties like bus association and matching criteria

![DBC File Manager UI](https://i.imgur.com/placeholder.png)

### File Table Columns

| Column | Description |
|--------|-------------|
| Filename | The name of the DBC file |
| Associated Bus | Which CAN bus this DBC file applies to (-1 = all buses) |
| Matching Criteria | How to match messages (Exact, J1939, GMLAN) |
| Label Filters | Whether to filter message labeling |

Sources: [dbc/dbcloadsavewindow.cpp:22-31](), [dbc/dbcloadsavewindow.cpp:80-89]()

### File Management Operations

- **New File**: Creates a blank DBC file that can be edited
- **Load**: Loads an existing DBC file from disk (supports .dbc, .json, or .csv formats)
- **Save**: Saves the currently selected DBC file to disk
- **Remove**: Removes the selected DBC file from the application
- **Edit**: Opens the selected file in the main DBC editor
- **Move Up/Down**: Changes the priority order of the files

Sources: [dbc/dbcloadsavewindow.cpp:138-239](), [ui/dbcloadsavewindow.ui:21-73]()

## Main DBC Editor UI

The Main DBC Editor (DBCMainEditor) provides a hierarchical tree view of the DBC file contents, organized by nodes, messages, and signals.

```mermaid
classDiagram
    class TreeViewItem {
        Node
        Message
        Signal
    }
    
    class TreeNodeTypes {
        DBCItemTypes::NODE
        DBCItemTypes::MESG
        DBCItemTypes::SIG
    }
    
    class TreeIcons {
        nodeIcon
        messageIcon
        signalIcon
        multiplexedSignalIcon
        multiplexorSignalIcon
    }
    
    TreeViewItem -- TreeNodeTypes : "identified by"
    TreeViewItem -- TreeIcons : "displayed with"
```

**Diagram: Main Editor Tree Structure**

Sources: [dbc/dbcmaineditor.cpp:54-58](), [dbc/dbcmaineditor.cpp:399-441]()

### Tree View Structure

The tree view displays the DBC elements in a hierarchical structure:

- Top level: Nodes (ECUs/controllers)
  - Second level: Messages sent by those nodes
    - Third level: Signals contained in those messages
      - Fourth level (possible): Multiplexed child signals

Each item in the tree is displayed with an icon that indicates its type:

- Node: Basic node icon
- Message: Message icon 
- Signal: One of three icons:
  - Regular signal
  - Multiplexor signal (controls which other signals are active)
  - Multiplexed signal (only active when multiplexor has certain values)

Sources: [dbc/dbcmaineditor.cpp:389-481]()

### Main Editor Controls

The main editor provides buttons for various operations:

- **Delete**: Remove the selected item
- **New Node**: Create a new node
- **New Message**: Create a new message under the selected node
- **New Signal**: Create a new signal under the selected message

There's also a search functionality to find specific items in the tree.

Sources: [dbc/dbcmaineditor.cpp:33-37](), [dbc/dbcmaineditor.cpp:173-205]()

### Editing Items

Double-clicking any item in the tree will open the appropriate editor:

- Node items open the Node Editor
- Message items open the Message Editor
- Signal items open the Signal Editor

Right-clicking on node items provides additional options:
- **Rebase all messages**: Change the base ID for a group of messages
- **Duplicate node**: Create a copy of the node and all its messages

Sources: [dbc/dbcmaineditor.cpp:257-346]()

## Node Editor

The Node Editor allows editing of node properties:
- Name
- Comment
- Associated attributes

## Message Editor

The Message Editor allows editing of message properties:
- Name
- ID (in hexadecimal)
- Length (number of bytes)
- Sender node
- Comment
- Background color for visualization
- Associated attributes

## Signal Editor

The Signal Editor (DBCSignalEditor) is the most complex component, allowing detailed editing of signal properties.

```mermaid
graph TD
    subgraph "Signal Editor"
        BasicProps["Basic Properties<br>- Name<br>- Comment<br>- Unit"]
        BitProps["Bit Properties<br>- Start Bit<br>- Bit Length<br>- Byte Order"]
        ValueProps["Value Properties<br>- Data Type<br>- Factor/Scale<br>- Offset/Bias<br>- Min/Max"]
        MultiplexProps["Multiplexing<br>- Not Multiplexed<br>- Multiplexor<br>- Multiplexed<br>- Extended"]
        ValTable["Value Table<br>- Raw Value<br>- Textual Meaning"]
        BitGrid["Bit Grid Visualization<br>- Visual placement<br>- Click to set position"]
    end
```

**Diagram: Signal Editor Components**

Sources: [dbc/dbcsignaleditor.cpp:25-641]()

### Signal Bit Properties

The Signal Editor provides a visual grid representation of the CAN message bytes, showing where the signal is positioned within the message. Users can:

- See the current start bit and length visualized in the grid
- Click on the grid to set the start bit position
- Specify the bit length directly
- Choose between Intel (little-endian) and Motorola (big-endian) byte order

Sources: [dbc/dbcsignaleditor.cpp:40-42](), [dbc/dbcsignaleditor.cpp:659-704]()

### Signal Value Properties

For each signal, the following value properties can be configured:

- **Value Type**:
  - Unsigned Integer
  - Signed Integer 
  - Single Precision Float
  - Double Precision Float
  - String
- **Scale/Factor**: Multiplier to convert raw value to engineering value
- **Offset/Bias**: Value added after scaling
- **Min/Max**: Range limits for the signal
- **Unit Name**: Unit of measurement for the signal

Sources: [dbc/dbcsignaleditor.cpp:32-36](), [dbc/dbcsignaleditor.cpp:145-240]()

### Signal Value Definitions

The Signal Editor includes a table for defining textual meanings for specific signal values:

| Value | Text |
|-------|------|
| 0 | "Off" |
| 1 | "On" |
| 2 | "Error" |
| ... | ... |

This feature is particularly useful for signals that represent states or enumerations.

Sources: [dbc/dbcsignaleditor.cpp:25-30](), [dbc/dbcsignaleditor.cpp:498-553]()

### Multiplexed Signals

The Signal Editor provides options for defining multiplexed signals:

- **Not Multiplexed**: Standard signal always present in the message
- **Multiplexor**: Signal that controls which other signals are active
- **Multiplexed**: Signal only present when the multiplexor has specific values
- **Extended Multiplexor**: Both a multiplexor and multiplexed by another signal

For multiplexed signals, users can specify:
- The parent multiplexor signal
- The value(s) or range(s) when the signal is active

Sources: [dbc/dbcsignaleditor.cpp:303-382](), [dbc/dbcsignaleditor.cpp:384-404]()

## Data Model Structure

The DBC data is structured using the following classes:

```mermaid
classDiagram
    class DBCFile {
        +fileName: String
        +messageHandler: DBCMessageHandler
        +dbc_nodes: List~DBC_NODE~
        +dbc_attributes: List~DBC_ATTRIBUTE~
        +getAssocBus()
        +setAssocBus()
        +loadFile()
        +saveFile()
    }
    
    class DBCMessageHandler {
        -messages: List~DBC_MESSAGE~
        -matchingCriteria: MatchingCriteria_t
        -filterLabelingEnabled: bool
        +findMsgByID()
        +addMessage()
        +removeMessage()
    }
    
    class DBC_MESSAGE {
        +ID: uint32_t
        +name: String
        +len: unsigned int
        +sender: DBC_NODE*
        +sigHandler: DBCSignalHandler
        +multiplexorSignal: DBC_SIGNAL*
    }
    
    class DBCSignalHandler {
        -sigs: List~DBC_SIGNAL~
        +findSignalByName()
        +addSignal()
        +removeSignal()
    }
    
    class DBC_SIGNAL {
        +name: String
        +startBit: int
        +signalSize: int
        +intelByteOrder: bool
        +valType: DBC_SIG_VAL_TYPE
        +factor: double
        +bias: double
        +isMultiplexor: bool
        +isMultiplexed: bool
        +multiplexedChildren: List~DBC_SIGNAL*~
        +multiplexParent: DBC_SIGNAL*
    }
    
    class DBC_NODE {
        +name: String
        +comment: String
    }
    
    DBCFile "1" --> "1" DBCMessageHandler
    DBCFile "1" --> "*" DBC_NODE
    DBCMessageHandler "1" --> "*" DBC_MESSAGE
    DBC_MESSAGE "1" --> "1" DBCSignalHandler
    DBC_MESSAGE "1" --> "1" DBC_NODE
    DBC_MESSAGE "0..1" --> "0..1" DBC_SIGNAL
    DBCSignalHandler "1" --> "*" DBC_SIGNAL
    DBC_SIGNAL "0..1" --> "*" DBC_SIGNAL
    DBC_SIGNAL "0..1" --> "0..1" DBC_SIGNAL
    DBC_SIGNAL "1" --> "1" DBC_NODE
```

**Diagram: DBC Data Model**

Sources: [dbc/dbc_classes.h:18-175](), [dbc/dbchandler.h:20-67](), [dbc/dbchandler.h:68-112]()

## Working with Multiplexed Signals

Multiplexed signals are a way to pack more information into a single CAN message by using a special signal (the multiplexor) to determine which other signals are present in the message.

```mermaid
graph TD
    subgraph "Message"
        MS["Multiplexor Signal<br>(Selector)"]
        S1["Signal 1<br>(When Selector = 0)"]
        S2["Signal 2<br>(When Selector = 0)"] 
        S3["Signal 3<br>(When Selector = 1)"]
        S4["Signal 4<br>(When Selector = 1)"]
        S5["Signal 5<br>(When Selector = 2-3)"]
        S6["Signal 6<br>(Always Present)"]
    end
    
    MS --> S1
    MS --> S2
    MS --> S3
    MS --> S4
    MS --> S5
```

**Diagram: Multiplexed Signal Relationships**

Sources: [dbc/dbc_classes.cpp:15-190](), [dbc/dbcsignaleditor.cpp:303-404]()

### Multiplexing Types

The DBC Editor supports several types of multiplexing:

1. **Standard Multiplexing**:
   - One signal is designated as the multiplexor
   - Other signals are linked to specific values of the multiplexor

2. **Extended Multiplexing**:
   - A signal can be both a multiplexor itself and multiplexed by another signal
   - Creates a hierarchical multiplexing structure

3. **Range-based Multiplexing**:
   - A multiplexed signal can be active for a range of multiplexor values
   - Format: `min-max` (e.g., `5-7` means active when multiplexor is 5, 6, or 7)

Sources: [dbc/dbc_classes.cpp:15-158](), [dbc/dbcsignaleditor.cpp:585-610]()

## Keyboard Shortcuts

The DBC Editor system provides several keyboard shortcuts for efficient editing:

| Key | Function |
|-----|----------|
| F1 | Show help for current window |
| F3 | Search forward in tree |
| F4 | Search backward in tree |
| F5 | Create new node |
| F6 | Create new message |
| F7 | Create new signal |
| Delete | Delete selected item |
| Ctrl+Z | Undo (in Signal Editor) |

Sources: [dbc/dbcmaineditor.cpp:94-124](), [dbc/dbcsignaleditor.cpp:427-443]()

## Conclusion

The DBC Editor UI provides a comprehensive set of tools for creating and modifying DBC files within SavvyCAN. The hierarchical structure allows for intuitive navigation of nodes, messages, and signals, while the specialized editors provide detailed control over each component's properties. Understanding the structure and relationships of the DBC data model is key to effectively using this system.

---

# Page: Analysis Tools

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

# Page: Graphing Window

# Graphing Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [re/graphingwindow.cpp](re/graphingwindow.cpp)
- [re/graphingwindow.h](re/graphingwindow.h)
- [re/newgraphdialog.cpp](re/newgraphdialog.cpp)
- [re/newgraphdialog.h](re/newgraphdialog.h)
- [ui/dbcsignaleditor.ui](ui/dbcsignaleditor.ui)
- [ui/newgraphdialog.ui](ui/newgraphdialog.ui)

</details>



The Graphing Window is a powerful visualization tool in SavvyCAN that allows users to display CAN bus data as graphs over time. It provides features for creating, configuring, and interacting with graphical representations of CAN signals. This component enables users to monitor signals in real-time, analyze historical data, and identify patterns or anomalies in CAN communications.

## Architecture and Core Components

The Graphing Window system is built around several key components that work together to provide data visualization capabilities.

```mermaid
classDiagram
    class GraphingWindow {
        -QList~GraphParams~ graphParams
        -QCustomPlot* graphingView
        -DBCHandler* dbcHandler
        -const QVector~CANFrame~* modelFrames
        +createGraph()
        +removeSelectedGraph()
        +editSelectedGraph()
        +updatedFrames()
        +contextMenuRequest()
    }
    
    class GraphParams {
        +uint32_t ID
        +int startBit numBits
        +bool intelFormat isSigned
        +double bias scale
        +int stride bus
        +QColor lineColor fillColor
        +int lineWidth
        +bool drawOnlyPoints
        +QCPGraph* ref
        +QString graphName
        +DBC_SIGNAL* associatedSignal
    }
    
    class NewGraphDialog {
        -DBCHandler* dbcHandler
        -int startBit dataLen
        -DBC_SIGNAL* assocSignal
        +getParams()
        +setParams()
        +loadNodes()
        +drawBitfield()
        +copySignalToParamsUI()
    }
    
    class QCustomPlot {
        +QCPAxis* xAxis yAxis
        +QCPLegend* legend
        +addGraph()
        +replot()
    }
    
    GraphingWindow --> GraphParams : "manages"
    GraphingWindow --> NewGraphDialog : "uses for config"
    GraphingWindow --> QCustomPlot : "displays with"
    GraphingWindow --> DBCHandler : "references"
    NewGraphDialog --> GraphParams : "configures"
    QCustomPlot --> GraphParams : "plots"
```

Sources: [re/graphingwindow.cpp:12-115](), [re/graphingwindow.h:14-114](), [re/newgraphdialog.h:12-45]()

## Data Flow

The Graphing Window processes CAN frames and transforms them into visual data points according to user-defined parameters.

```mermaid
flowchart TD
    CANFrames["CAN Frames"] --> |"updatedFrames()"| GraphingWindow
    GraphingWindow --> |"filter by ID/bus"| ProcessFrames["Process Matching Frames"]
    ProcessFrames --> |"appendToGraph()"| ExtractData["Extract Signal Data"]
    ExtractData --> |"apply scale/bias"| DataPoints["Data Points"]
    DBCHandler --> |"signal definitions"| NewGraphDialog
    User --> |"add graph"| NewGraphDialog
    NewGraphDialog --> |"configure"| GraphParams["Graph Parameters"]
    GraphParams --> |"createGraph()"| GraphingWindow
    DataPoints --> |"addData()"| QCPGraph["QCP Graph Object"]
    QCPGraph --> |"replot()"| Display["Display Graph"]
    User --> |"interact"| Display
    Display --> |"events"| GraphingWindow
```

Sources: [re/graphingwindow.cpp:180-257](), [re/graphingwindow.cpp:602-638]()

## Graph Parameters

Each graph is defined by a set of parameters that control both data extraction and visual appearance. The `GraphParams` structure contains these settings:

| Parameter | Description | Default |
|-----------|-------------|---------|
| ID | CAN message ID to monitor | (required) |
| startBit | First bit position of the signal | 0 |
| numBits | Number of bits in the signal | 1 |
| intelFormat | Intel (little-endian) byte order | varies |
| isSigned | Whether to interpret as signed value | false |
| mask | Bit mask to apply to data | 0xFFFFFFFF |
| bias | Value added after scaling | 0.0 |
| scale | Multiplication factor | 1.0 |
| stride | Only process every Nth frame | 1 |
| bus | Which CAN bus to use (-1 for all) | -1 |
| lineColor | Color of the graph line | (random) |
| fillColor | Color for area under graph | (transparent) |
| lineWidth | Thickness of the line | 1 |
| drawOnlyPoints | Show only points, not lines | false |
| pointType | Style of points | 0 (None) |
| graphName | Label for the graph | (empty) |
| associatedSignal | DBC signal if applicable | nullptr |

Sources: [re/graphingwindow.h:14-47](), [re/newgraphdialog.cpp:288-315]()

## Creating Graphs

Users can create new graphs through the New Graph Dialog, which provides a visual interface for configuring graph parameters.

```mermaid
flowchart TD
    Start["Add New Graph"] --> ShowDialog["Show NewGraphDialog"]
    
    subgraph "Parameter Configuration"
        ManualParams["Manual Parameter Entry"] --> ConfigID["Configure CAN ID"]
        ConfigID --> SelectBits["Select Start Bit/Length"]
        SelectBits --> ConfigScaling["Configure Scaling Options"]
        
        DBCSignal["DBC Signal Selection"] --> SelectNode["Select Node"]
        SelectNode --> SelectMessage["Select Message"]
        SelectMessage --> SelectSignal["Select Signal"]
        SelectSignal --> CopyParams["Copy Signal Parameters"]
    end
    
    subgraph "Visual Configuration"
        VisualOptions["Visual Options"] --> LineColor["Set Line Color"]
        LineColor --> LineWidth["Set Line Width"]
        LineWidth --> PointStyle["Configure Point Style"]
        PointStyle --> FillColor["Set Fill Color/Opacity"]
    end
    
    ShowDialog --> ManualParams
    ShowDialog --> DBCSignal
    CopyParams --> ConfigScaling
    ConfigScaling --> VisualOptions
    VisualOptions --> CreateGraph["Create Graph"]
    CreateGraph --> DisplayGraph["Display Graph"]
```

Sources: [re/newgraphdialog.cpp:96-98](), [re/newgraphdialog.cpp:199-286](), [re/newgraphdialog.cpp:474-502]()

The dialog includes a bit field visualization tool that helps users select the correct bits within CAN messages:

1. The grid shows the 8 bytes of a CAN message as a bit field
2. Users click on the starting bit position
3. The length of the signal is visualized in the grid
4. Different coloring distinguishes the start bit from other bits in the signal

Sources: [re/newgraphdialog.cpp:413-472](), [ui/newgraphdialog.ui:48-62]()

## DBC Integration

The Graphing Window integrates with SavvyCAN's DBC system to simplify graph creation from known signals:

1. Users can select a node, message, and signal from loaded DBC files
2. Signal parameters (scaling, bit position, etc.) are automatically applied
3. The system maintains an association between the graph and the DBC signal

This integration allows for meaningful signal names and proper scaling factors to be applied automatically.

Sources: [re/newgraphdialog.cpp:318-411](), [re/newgraphdialog.cpp:474-502]()

## Interacting with Graphs

The Graphing Window provides rich interaction capabilities for data exploration:

```mermaid
flowchart TD
    Graph["Graph View"] --> |"click"| SelectGraph["Select Graph"]
    Graph --> |"double-click"| CenterMainWindow["Center Main Window on Time"]
    Graph --> |"mouse wheel"| Zoom["Zoom In/Out"]
    Graph --> |"drag"| Pan["Pan View"]
    
    Axes["Axes"] --> |"double-click"| ChangeLabel["Change Axis Label"]
    Axes --> |"select"| ZoomAxis["Zoom Only Selected Axis"]
    
    Legend["Legend"] --> |"click"| SelectFromLegend["Select Graph from Legend"]
    Legend --> |"double-click"| EditGraph["Edit Selected Graph"]
    Legend --> |"context menu"| MoveLegend["Move Legend Position"]
    
    ContextMenu["Context Menu"] --> SaveImage["Save Graph Image"]
    ContextMenu --> SaveDefinitions["Save Graph Definitions"]
    ContextMenu --> LoadDefinitions["Load Graph Definitions"]
    ContextMenu --> SaveSpreadsheet["Save Spreadsheet of Data"]
    ContextMenu --> ToggleFollow["Toggle Follow Mode"]
    ContextMenu --> AddGraph["Add New Graph"]
    ContextMenu --> EditSelectedGraph["Edit Selected Graph"]
    ContextMenu --> RemoveGraph["Remove Selected Graph"]
    ContextMenu --> ResetView["Reset View"]
    ContextMenu --> RescaleToData["Rescale to Data"]
```

Sources: [re/graphingwindow.cpp:260-293](), [re/graphingwindow.cpp:333-350](), [re/graphingwindow.cpp:352-386](), [re/graphingwindow.cpp:440-464](), [re/graphingwindow.cpp:655-700]()

Key interaction features include:

- **Zooming**: Using mouse wheel or zoom buttons to adjust the view scale
- **Panning**: Dragging to move around the graph area
- **Selection**: Clicking graphs, axes, or legend items to select them
- **Detailed Information**: Showing X/Y coordinates and using tracers to highlight specific points
- **Axis Control**: Double-clicking axes to adjust scaling or labels
- **Follow Mode**: Automatically scrolling to show the latest data

Sources: [re/graphingwindow.cpp:525-565](), [re/graphingwindow.cpp:239-256](), [re/graphingwindow.cpp:651-653]()

## Graph Operations

The system provides several operations for managing graphs:

### Creating and Editing Graphs

- Add new graphs through the context menu
- Edit existing graphs by double-clicking on them in the legend
- Remove selected graphs or all graphs

Sources: [re/graphingwindow.cpp:566-621](), [re/graphingwindow.cpp:622-636]()

### Saving and Loading

- **Save Graph Images**: Export as PDF, PNG, or JPEG
- **Save Graph Definitions**: Store graph parameters for later use
- **Load Graph Definitions**: Restore previously configured graphs
- **Export Data**: Save graph data as CSV spreadsheets

Sources: [re/graphingwindow.cpp:702-739](), [re/graphingwindow.cpp:741-863](), [re/graphingwindow.cpp:865-950](), [re/graphingwindow.cpp:952-1044]()

## Real-time Updates

The Graphing Window can display data in real-time as new CAN frames arrive:

1. The `updatedFrames()` method is called when new frames are received
2. Each graph configuration is checked against the new frames
3. Matching frames are processed and added to the appropriate graphs
4. The display is updated to show the new data points
5. If "Follow Mode" is enabled, the view automatically scrolls to show new data

Sources: [re/graphingwindow.cpp:180-257]()

## Advanced Features

### Data Scaling and Processing

- Apply scaling factors and bias to raw values
- Support for both signed and unsigned data
- Apply bit masks for working with specific bits within larger data fields
- Handle both Intel (little-endian) and Motorola (big-endian) byte ordering

Sources: [re/graphingwindow.cpp:892-899]()

### Visual Customization

- Configure line colors, widths, and styles
- Set fill colors with transparency for area under the graph
- Choose from multiple point styles (dot, cross, square, etc.)
- Customize axis labels and scales

Sources: [re/newgraphdialog.cpp:101-117](), [re/newgraphdialog.ui:287-377]()

### View Management

- Reset view to show all data
- Rescale axes to fit the data
- Zoom in/out for detailed analysis
- Follow mode to track the latest data

Sources: [re/graphingwindow.cpp:503-523](), [re/graphingwindow.cpp:644-648]()

## Integration with Main Window

The Graphing Window integrates with other parts of SavvyCAN:

- When a graph point is double-clicked, the main window jumps to show that specific time
- When the main window signals a specific time/ID, the graph can center on that point
- Updates automatically when new frames are received or when the frame cache changes

Sources: [re/graphingwindow.cpp:270-293](), [re/graphingwindow.cpp:295-312](), [re/graphingwindow.cpp:86-86]()

## Summary

The Graphing Window is a versatile tool for visualizing CAN data. It supports various data formats, provides rich interaction capabilities, and integrates with DBC files for signal interpretation. Users can create multiple graphs with custom parameters, save configurations for later use, and export data for further analysis.

---

# Page: Frame Information Window

# Frame Information Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [re/flowviewwindow.cpp](re/flowviewwindow.cpp)
- [re/flowviewwindow.h](re/flowviewwindow.h)
- [re/frameinfowindow.cpp](re/frameinfowindow.cpp)
- [re/frameinfowindow.h](re/frameinfowindow.h)
- [ui/flowviewwindow.ui](ui/flowviewwindow.ui)
- [ui/frameinfowindow.ui](ui/frameinfowindow.ui)

</details>



## Purpose and Scope

The Frame Information Window provides detailed analysis and statistical information about CAN frames with specific IDs. Unlike the Flow View Window [#6.3]() which focuses on animated playback of frame data changes, this window concentrates on comprehensive statistical analysis, pattern detection, and visualization of frame characteristics. It enables engineers to investigate bit-level behavior, timing patterns, and signal distributions within selected CAN messages.

## Architecture and Data Flow

The Frame Information Window is implemented as a QDialog-based component that processes CAN frames from the application's main frame model. It extracts statistical information and renders multiple visualizations to help analyze frame data patterns.

### Component Architecture

```mermaid
classDiagram
    class FrameInfoWindow {
        -QList~CANFrame~ frameCache
        -QList~int~ foundID
        -const QVector~CANFrame~ *modelFrames
        -DBCHandler *dbcHandler
        -QCustomPlot *graphByte[8]
        -QCustomPlot *graphHistogram
        -CANDataGrid *heatmap
        +updateDetailsWindow(QString)
        +updatedFrames(int)
        +saveDetails()
        -refreshIDList()
        -setupByteGraph()
    }
    
    class QCustomPlot {
        +addGraph()
        +clearGraphs()
        +replot()
    }
    
    class CANDataGrid {
        +setHeat()
        +setMode()
    }
    
    class QTreeWidget {
        +addTopLevelItem()
        +clear()
    }
    
    class DBCHandler {
        +findMessageForFilter()
    }
    
    FrameInfoWindow --> "8" QCustomPlot : "contains"
    FrameInfoWindow --> CANDataGrid : "contains"
    FrameInfoWindow --> QTreeWidget : "uses"
    FrameInfoWindow --> DBCHandler : "references"
    FrameInfoWindow ..> "many" CANFrame : "processes"
```

Sources: [re/frameinfowindow.h:1-62](), [re/frameinfowindow.cpp:16-130]()

### Data Processing Flow

```mermaid
flowchart TD
    A["CANFrame Model"] --> B["Frame Cache"]
    B --> C["Frame Analysis Process"]
    C --> D["Byte Analysis"]
    C --> E["Bit Analysis"]
    C --> F["Timing Analysis"]
    C --> G["DBC Signal Analysis"]
    
    D --> H["Byte Graphs (8)"]
    E --> I["Bit Histogram"] 
    E --> J["Bitchange Heatmap"]
    F --> K["Time Interval Histogram"]
    G --> L["Signal Statistics"]
    
    H --> M["UI Presentation"]
    I --> M
    J --> M
    K --> M
    L --> M
```

Sources: [re/frameinfowindow.cpp:370-811]()

## UI Components

The Frame Information Window is divided into several key areas, each providing different analytical perspectives on the selected CAN frame ID:

```mermaid
flowchart LR
    subgraph "FrameInfoWindow"
        direction LR
        A["Frame ID List"] --> B["Details Tree"]
        
        subgraph "Visualization Section"
            direction TB
            C["Heatmap"] 
            D["Bit Histogram"]
            E["Byte Graphs (8)"]
            F["Interval Histogram"]
        end
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
```

Sources: [ui/frameinfowindow.ui:1-164]()

### Frame ID List

Located on the left side of the window, this list displays all unique CAN IDs found in the capture. When a user selects an ID, the window analyzes all frames with that ID and updates all visualizations.

```
ui->listFrameID->setCurrentRow(0);
```

Sources: [re/frameinfowindow.cpp:237-240]()

### Details Tree

The central tree widget displays hierarchical statistical information about the selected ID:

| Section | Description |
|---------|-------------|
| ID Header | Frame ID in decimal and hex format |
| Protocol Decoding | J1939 and GMLAN protocol information (if applicable) |
| Frame Statistics | Count, data length, timing statistics |
| Byte Analysis | Per-byte statistics and value histograms |
| Bit Field Histogram | Distribution of individual bit states |
| Bit Change Heatmap | Analysis of which bits change most frequently |
| Signal Analysis | DBC signal value distribution (if available) |

Sources: [re/frameinfowindow.cpp:425-770]()

### Visualization Components

#### Heatmap

A grid visualization showing which bits change most frequently across all frames with the selected ID. Brighter areas indicate bits that change more often, helping identify counters, status bits, and dynamic data.

```cpp
heatmap = new CANDataGrid();
heatmap->setMode(GridMode::HEAT_VIEW);
ui->gridUpper->addWidget(heatmap, 1, 0);
```

Sources: [re/frameinfowindow.cpp:47-50](), [re/frameinfowindow.cpp:735-753]()

#### Bit Histogram

A bar graph showing the distribution of each bit position being set (1) across all frames with the selected ID:

```cpp
graphHistogram = new QCustomPlot();
ui->gridUpper->addWidget(graphHistogram, 1, 1);
```

Sources: [re/frameinfowindow.cpp:52-78](), [re/frameinfowindow.cpp:773-786]()

#### Byte Graphs

Eight individual graphs showing how each byte's value changes over time or frame sequence:

```cpp
for (int i = 0; i < 8; i++) {
    graphByte[i] = new QCustomPlot();
    setupByteGraph(graphByte[i], i);
    ui->gridLower->addWidget(graphByte[i], i / 4, i & 3);
}
```

Sources: [re/frameinfowindow.cpp:40-45](), [re/frameinfowindow.cpp:132-168](), [re/frameinfowindow.cpp:787-795]()

#### Interval Histogram

Shows the distribution of time intervals between consecutive frames, helping identify timing patterns and anomalies:

```cpp
ui->timeHistogram->xAxis->setLabel("Interval (ms)");
ui->timeHistogram->yAxis->setLabel("Occurrences");
```

Sources: [re/frameinfowindow.cpp:79-96](), [re/frameinfowindow.cpp:797-810]()

## Core Analysis Functions

### Frame Statistics Calculation

When a user selects a frame ID, the `updateDetailsWindow()` method performs comprehensive statistical analysis:

```cpp
void FrameInfoWindow::updateDetailsWindow(QString newID)
{
    // Extract frames with the selected ID into frameCache
    // Calculate statistics for these frames
    // Generate visualizations
    // Update UI components
}
```

Key statistics calculated include:

- Frame count
- Data length (min/max)
- Timing statistics:
  - Average interval
  - Minimum/maximum intervals
  - Interval standard deviation
  - 5th/95th percentile interval range

Sources: [re/frameinfowindow.cpp:371-409](), [re/frameinfowindow.cpp:658-684]()

### Byte and Bit Pattern Analysis

For each byte position in the frame, the window calculates:

- Minimum and maximum values
- Changed bits (logical OR of all differences)
- Value histogram
- Bit distribution

```cpp
// For each byte in the frame
for (int c = 0; c < maxLen; c++) {
    // Create data structures for this byte
    dataBase = new QTreeWidgetItem();
    histBase = new QTreeWidgetItem();
    
    // Add changed bits information
    tempItem = new QTreeWidgetItem();
    QString builder;
    builder = tr("Changed bits: 0x") + QString::number(changedBits[c], 16) + 
              "  (" + Utility::formatByteAsBinary(changedBits[c]) + ")";
    tempItem->setText(0, builder);
    dataBase->addChild(tempItem);
    
    // Add value range information
    // Add histogram entries
}
```

Sources: [re/frameinfowindow.cpp:687-716]()

### Bit Change Analysis

The window calculates how frequently each bit changes across all frames with the selected ID:

```cpp
// Calculate bit flip heat (change frequency)
for (int j = 0; j < 64; j++) bitFlipHeat[j] /= (double)frameCache.count();

// Create the bitchange heatmap display
dataBase = new QTreeWidgetItem();
dataBase->setText(0, tr("Bitchange Heatmap"));
// For each bit position
for (int c = 0; c < 8 * maxLen; c++) {
    // Calculate and display heat value
    uint8_t heat = bitFlipHeat[c] * 255;
    if ((heat < 1) && (bitFlipHeat[c] > 0.0001)) heat = 1;
    heatVals[c] = heat;
}
heatmap->setHeat(heatVals);
```

Sources: [re/frameinfowindow.cpp:609-753]()

### DBC Signal Integration

If a matching message definition is found in loaded DBC files, the window decodes signals and displays their value distribution:

```cpp
DBC_MESSAGE *msg = dbcHandler->findMessageForFilter(targettedID, nullptr);
if (msg) {
    int numSignals = msg->sigHandler->getCount();
    for (int i = 0; i < numSignals; i++) {
        DBC_SIGNAL *sig = msg->sigHandler->findSignalByIdx(i);
        if (sig) {
            if (sig->isSignalInMessage(frameCache.at(j))) {
                QString sigVal;
                if (sig->processAsText(frameCache.at(j), sigVal, false)) {
                    signalInstances[sig->name][sigVal] = signalInstances[sig->name][sigVal] + 1;
                }
            }
        }
    }
}
```

Sources: [re/frameinfowindow.cpp:526-605]()

## Event Handling and User Interaction

### Mouse Interaction with Graphs

The window implements event handlers for mouse interactions with the graph components:

```cpp
void FrameInfoWindow::mousePress()
{
    QCustomPlot *plot = qobject_cast<QCustomPlot *>(sender());
    if (!plot) return;
    // Handle axis dragging based on selected axis
}

void FrameInfoWindow::mouseWheel()
{
    QCustomPlot *plot = qobject_cast<QCustomPlot *>(sender());
    if (!plot) return;
    // Handle zooming based on selected axis
}
```

Sources: [re/frameinfowindow.cpp:170-199]()

### Double-Click to Focus

Double-clicking on a byte graph toggles between showing all graphs and focusing on just the selected graph:

```cpp
void FrameInfoWindow::mouseDoubleClick()
{
    QCustomPlot *plot = qobject_cast<QCustomPlot *>(sender());
    bool hideMode = true;
    
    // Check if any graphs are currently hidden
    for (int i = 0; i < 8; i++) {
        if (ui->gridLower->itemAt(i)->widget()->isHidden()) hideMode = false;
    }
    
    if (hideMode) {
        // Hide all graphs except the one that was clicked
        for (int i = 0; i < 8; i++) {
            if (ui->gridLower->itemAt(i)->widget() == (plot))
                qDebug() << "Idx " << i << " matched!";
            else 
                ui->gridLower->itemAt(i)->widget()->setHidden(true);
        }
    } else {
        // Show all graphs
        for (int i = 0; i < 8; i++) {
            ui->gridLower->itemAt(i)->widget()->setHidden(false);
        }
    }
}
```

Sources: [re/frameinfowindow.cpp:204-229]()

### Data Export

Analysis results can be saved to a text file with the `saveDetails()` method:

```cpp
void FrameInfoWindow::saveDetails()
{
    // Show file save dialog
    // Process each frame ID
    for (int i = 0; i < ui->listFrameID->count(); i++) {
        updateDetailsWindow(FilterUtility::getId(ui->listFrameID->item(i)));
        dumpNode(ui->treeDetails->invisibleRootItem(), outFile, 0);
        outFile->write("\n\n");
    }
}
```

Sources: [re/frameinfowindow.cpp:841-883]()

## Integration with SavvyCAN System

The Frame Information Window integrates with other SavvyCAN components through these primary connections:

```mermaid
flowchart TD
    A["MainWindow"] -->|"framesUpdated signal"| B["FrameInfoWindow"]
    C["CANFrameModel"] -->|"frame data"| B
    B -->|"findMessageForFilter"| D["DBCHandler"]
    D -->|"decoded signals"| B
    B -->|"sendCenterTimeID \n(indirectly)"| E["Other Analysis Windows"]
```

Sources: [re/frameinfowindow.cpp:34](), [re/frameinfowindow.cpp:127-130]()

### Connection to Frame Updates

The window listens for frame updates from the main window:

```cpp
connect(MainWindow::getReference(), &MainWindow::framesUpdated, this, &FrameInfoWindow::updatedFrames);
```

When new frames arrive, the `updatedFrames()` method updates the ID list and refreshes analysis if the currently selected ID is affected.

Sources: [re/frameinfowindow.cpp:34](), [re/frameinfowindow.cpp:307-368]()

### DBC Integration

The window retrieves message definitions from the DBC handler to decode signals:

```cpp
dbcHandler = DBCHandler::getReference();
// ...
DBC_MESSAGE *msg = dbcHandler->findMessageForFilter(targettedID, nullptr);
```

This enables signal-level analysis when a matching message definition is available.

Sources: [re/frameinfowindow.cpp:129](), [re/frameinfowindow.cpp:526]()

## Summary

The Frame Information Window provides comprehensive analysis of CAN frames, serving as an essential diagnostic tool for understanding message structures, identifying patterns, and detecting anomalies in CAN communication. Its visualizations and statistical analysis help engineers gain insights into both frame-level characteristics and signal-level behaviors when DBC definitions are available.

Sources: [re/frameinfowindow.cpp:1-894]()

---

# Page: Flow View Window

# Flow View Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canfilter.cpp](canfilter.cpp)
- [re/flowviewwindow.cpp](re/flowviewwindow.cpp)
- [re/flowviewwindow.h](re/flowviewwindow.h)
- [re/frameinfowindow.cpp](re/frameinfowindow.cpp)
- [re/frameinfowindow.h](re/frameinfowindow.h)
- [ui/flowviewwindow.ui](ui/flowviewwindow.ui)
- [ui/frameinfowindow.ui](ui/frameinfowindow.ui)

</details>



The Flow View Window is a powerful visualization tool in SavvyCAN that allows users to analyze how CAN data changes over time for a specific frame ID. It combines both bit-level visualization and time-series graphing to provide comprehensive insight into CAN bus data patterns and transitions.

## Overview

```mermaid
flowchart TD
    subgraph "Flow View Window Components"
        ListID["Frame ID List"]
        PlayCtrl["Playback Controls"]
        DataVals["Data Values Display"]
        FView["Flow View Grid"]
        GView["Graphical View"]
        Triggers["Trigger Settings"]
    end

    User -->|"Select Frame ID"| ListID
    ListID -->|"Load data for ID"| DataVals
    ListID -->|"Populate visualizations"| FView
    ListID -->|"Create graphs"| GView
    PlayCtrl -->|"Control timeline"| DataVals
    PlayCtrl -->|"Update"| FView
    PlayCtrl -->|"Update"| GView
    Triggers -->|"Pause at specified values"| PlayCtrl
```

Sources: [re/flowviewwindow.cpp:12-142](), [re/flowviewwindow.h:14-81](), [ui/flowviewwindow.ui]()

The Flow View Window provides a detailed view of how the data bytes in a specific CAN frame change over time. This visualization is particularly useful for:

- Analyzing data patterns in CAN messages
- Identifying bit toggles and transitions
- Understanding the timing of CAN data changes
- Spotting correlations between different bytes in the same message

## Interface Layout

The Flow View Window is divided into several key areas:

```mermaid
graph TD
    subgraph "Flow View Interface"
        direction TB
        A["ID Selection Panel"] ---|"Left"| Main["Main Interface"]
        Main ---|"Contains"| TOP["Timeline Slider"]
        Main ---|"Contains"| MID["Main Content Area"]
        
        subgraph "Main Content Area"
            direction LR
            B["Playback Controls"] --- C["Data Values Panel"]
            C --- D["Visualization Area"]
            
            subgraph "Visualization Area"
                E["Flow View Grid"]
                F["Graph View"]
            end
        end
    end
```

Sources: [ui/flowviewwindow.ui:4-1629]()

1. **ID Selection Panel**: Lists all available CAN IDs found in the current data
2. **Timeline Slider**: Controls the current position in the timeline of frames
3. **Playback Controls**: Buttons for navigation through frames (play, pause, stop, etc.)
4. **Data Values Panel**: Shows reference values and current values in hex format
5. **Flow View Grid**: Bit-level visualization showing data changes
6. **Graph View**: Time-series graphs of byte values

## Key Features

### Frame Selection and Navigation

The window allows you to select a specific CAN frame ID from the list on the left side. Once selected, you can navigate through all instances of that frame using:

- **Playback controls**: Play, pause, stop, step forward/backward
- **Timeline slider**: Direct positioning within the frame sequence
- **Playback speed adjustment**: Control how fast the playback occurs

Sources: [re/flowviewwindow.cpp:624-679](), [re/flowviewwindow.cpp:681-740]()

### Data Visualization

The Flow View Window offers two complementary visualization methods:

#### Flow View Grid

The Flow View Grid visualizes bytes as a grid of cells, with each cell representing a bit. This allows you to see bit-level changes between frames. The grid:

- Highlights changed bits
- Shows the transition between reference and current values
- Allows clicking on bits to set trigger points

Sources: [re/flowviewwindow.cpp:772-797](), [re/flowviewwindow.cpp:267-275]()

#### Data Graphs

The graphical view plots byte values over time, with:

- Individual colored lines for each byte (0-7)
- Options to show/hide specific byte graphs
- Adjustable graph range
- Time-based or sequential frame-based x-axis

Sources: [re/flowviewwindow.cpp:550-606](), [re/flowviewwindow.cpp:252-266]()

### Reference Values and Comparison

The Flow View Window maintains two sets of values:

1. **Reference Values**: A baseline for comparison
2. **Current Values**: The values at the current playback position

The "Auto Reference" option automatically sets the reference values to the previous frame's values, allowing you to see changes between consecutive frames.

Sources: [re/flowviewwindow.cpp:772-797](), [ui/flowviewwindow.ui:329-573]()

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant FlowViewWindow
    participant CANFrameModel as "CANFrameModel"
    participant Visualization as "Visualization Components"
    
    User->>FlowViewWindow: Select CAN ID
    FlowViewWindow->>CANFrameModel: Request frames with ID
    CANFrameModel-->>FlowViewWindow: Return matching frames
    FlowViewWindow->>FlowViewWindow: Create frameCache
    FlowViewWindow->>Visualization: Update Flow View
    FlowViewWindow->>Visualization: Create/Update Graphs
    
    User->>FlowViewWindow: Use playback controls
    FlowViewWindow->>FlowViewWindow: Update position
    FlowViewWindow->>Visualization: Update displays
    
    Note over FlowViewWindow,Visualization: On new frames received
    CANFrameModel-->>FlowViewWindow: Signal new frames
    FlowViewWindow->>FlowViewWindow: Process new frames
    FlowViewWindow->>Visualization: Update if matching current ID
```

Sources: [re/flowviewwindow.cpp:624-679](), [re/flowviewwindow.cpp:444-542]()

## Key Classes and Components

The Flow View Window functionality is primarily implemented in the `FlowViewWindow` class:

| Component | Description |
|-----------|-------------|
| `FlowViewWindow` | Main window class that manages the UI and interactions |
| `CANDataGrid` (flowView) | Widget for bit-level visualization of data |
| `QCustomPlot` (graphView) | Widget for time-series graphing |
| `frameCache` | Local storage of selected CAN frames |
| `refBytes` and `currBytes` | Arrays storing reference and current data values |
| `triggerValues` and `triggerBits` | Settings for playback triggers |
| `playbackTimer` | Timer for controlling automatic playback |

Sources: [re/flowviewwindow.h:14-81]()

## Usage and Workflows

### Basic Usage Flow

1. Select a CAN frame ID from the list on the left
2. Use playback controls to navigate through frames
3. Observe data changes in both Flow View and Graph View
4. Optionally set trigger values to stop at specific data changes

### Advanced Features

#### Bit-level Triggers

You can set the Flow View to pause playback when specific bits change:

1. Click on bits in the Flow View grid to mark them as trigger bits
2. During playback, the window will pause when any of those bits change state

Sources: [re/flowviewwindow.cpp:267-275](), [re/flowviewwindow.cpp:826-868]()

#### Data Value Triggers

You can also set trigger values for entire bytes:

1. Enter values in the "Data Seek Values" fields
2. Playback will pause when any byte matches its corresponding trigger value

Sources: [re/flowviewwindow.cpp:284-292](), [re/flowviewwindow.cpp:772-814]()

#### Synchronization with Other Windows

The "Synchronize windows" option allows the Flow View to synchronize with other visualization windows, making it possible to correlate data across multiple views.

Sources: [re/flowviewwindow.cpp:822](), [re/flowviewwindow.cpp:872]()

## Interaction with CAN Data

```mermaid
classDiagram
    class FlowViewWindow {
        -QList~CANFrame~ frameCache
        -const QVector~CANFrame~* modelFrames
        -unsigned char refBytes[64]
        -unsigned char currBytes[64]
        +changeID(QString)
        +updatedFrames(int)
        +updatePosition(bool)
        +updateDataView()
    }
    
    class CANDataGrid {
        +setReference(byte*, bool)
        +updateData(byte*, bool)
        +setCellTextState(int, GridTextState)
    }
    
    class QCustomPlot {
        +addGraph()
        +replot()
    }
    
    FlowViewWindow --> CANDataGrid : displays data in
    FlowViewWindow --> QCustomPlot : plots data in
    FlowViewWindow ..> "CANFrame" : processes
```

Sources: [re/flowviewwindow.h:50-67](), [re/flowviewwindow.cpp:772-814]()

## Settings and Customization

The Flow View Window supports several customization options:

| Setting | Description |
|---------|-------------|
| Auto Reference | Automatically set reference values to previous frame |
| Graph by timestamp | Use actual timestamps for x-axis instead of frame sequence |
| Graph range | Adjust the number of frames shown in the graph view |
| Live Mode | Continuously update to show the most recent frame |
| Loop Playback | Cycle back to the beginning when reaching the end during playback |
| Playback Speed | Control the interval between frames during auto-playback |

Sources: [ui/flowviewwindow.ui:274-323](), [ui/flowviewwindow.ui:1560-1586]()

## Technical Implementation Details

The Flow View Window processes and displays CAN frames through several key methods:

1. `changeID()`: Loads all frames for a specific ID into the local cache
2. `createGraph()`: Sets up graphing for each byte in the message
3. `updateDataView()`: Updates all UI elements with current data
4. `updatePosition()`: Handles navigation between frames
5. `timerTriggered()`: Called at intervals during playback to update the display
6. `updatedFrames()`: Processes new frames as they arrive

The window also supports saving visualizations to files (PNG, JPEG, PDF) for external use and documentation.

Sources: [re/flowviewwindow.cpp:630-679](), [re/flowviewwindow.cpp:550-606](), [re/flowviewwindow.cpp:772-814](), [re/flowviewwindow.cpp:825-874](), [re/flowviewwindow.cpp:749-770](), [re/flowviewwindow.cpp:444-542](), [re/flowviewwindow.cpp:370-441]()

## Relationship with Other Windows

The Flow View Window can interact with other windows in SavvyCAN:

```mermaid
graph TD
    MainWindow["MainWindow"]
    FlowView["Flow View Window"]
    FrameInfo["Frame Info Window"]
    Graphing["Graphing Window"]
    
    MainWindow -->|"Frame updates"| FlowView
    MainWindow -->|"Frame updates"| FrameInfo
    MainWindow -->|"Frame updates"| Graphing
    
    FlowView -->|"Time synchronization"| FrameInfo
    FlowView -->|"Time synchronization"| Graphing
    
    User -->|"Select frame"| FlowView
    User -->|"Control playback"| FlowView
    User -->|"Set triggers"| FlowView
```

Sources: [re/flowviewwindow.cpp:130](), [re/flowviewwindow.cpp:100-101]()

For more detailed information on analyzing specific frame data, see the [Frame Information Window](#6.2).

---

# Page: Frame Playback

# Frame Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frameplaybackobject.cpp](frameplaybackobject.cpp)
- [frameplaybackobject.h](frameplaybackobject.h)
- [frameplaybackwindow.cpp](frameplaybackwindow.cpp)
- [frameplaybackwindow.h](frameplaybackwindow.h)

</details>



## Purpose and Scope

The Frame Playback system in SavvyCAN allows users to replay captured CAN frames back onto a CAN bus. This feature is useful for testing, simulating, and diagnosing CAN networks by replaying previously captured traffic. You can load frames from files or use live-captured data, control playback direction and speed, filter which frames are sent, and configure sequence playback with looping capabilities.

For sending individual custom frames instead of replaying captured frames, see [Frame Sending](#7.1).

## System Architecture

The Frame Playback system consists of two main components that work together:

1. **FramePlaybackWindow** - The UI component that presents controls to the user
2. **FramePlaybackObject** - The backend component that handles actual frame playback in a separate thread

### Frame Playback System Architecture

```mermaid
classDiagram
    class FramePlaybackWindow {
        -ui
        -playbackObject
        -seqItems
        -currentSeqItem
        -currentSeqNum
        -isPlaying
        +btnPlayClick()
        +btnReverseClick()
        +btnStopClick()
        +btnBackOneClick()
        +btnFwdOneClick()
        +btnPauseClick()
    }
    
    class FramePlaybackObject {
        -currentPosition
        -playbackTimer
        -sendingBuffer
        -currentSeqItem
        -playbackActive
        -playbackForward
        +startPlaybackForward()
        +startPlaybackBackward()
        +stepPlaybackForward()
        +stepPlaybackBackward()
        +stopPlayback()
        +pausePlayback()
    }
    
    class SequenceItem {
        +filename
        +data
        +idFilters
        +maxLoops
        +currentLoopCount
    }
    
    class CANConManager {
        +getInstance()
        +sendFrames()
    }
    
    FramePlaybackWindow --> FramePlaybackObject : uses
    FramePlaybackWindow --> "0..*" SequenceItem : manages
    FramePlaybackObject --> "1" SequenceItem : references
    FramePlaybackObject --> CANConManager : sends frames via
```

Sources: [frameplaybackwindow.h:14-74](), [frameplaybackobject.h:13-100]()

## Playback Sequence Concept

In SavvyCAN's Frame Playback system, you work with a sequence of playback items. Each sequence item can be:
- A loaded file of CAN frames
- A snapshot of live-captured frames

Each sequence item maintains:
- Its own frame data
- ID filters for controlling which frames are sent
- Loop settings for repeated playback

When playback reaches the end of one sequence item, it moves to the next item in the sequence. When it reaches the end of the sequence, it either stops or loops back to the beginning based on the loop setting.

```mermaid
flowchart TD
    Start["Start Playback"] --> LoadSeq["Load Sequence Items\n(Files/Live Capture)"]
    LoadSeq --> PlayFirst["Play First Sequence Item"]
    PlayFirst --> SendFrame["Send Frame"]
    SendFrame --> LastFrame{"Last Frame\nin Item?"}
    LastFrame -- "No" --> NextFrame["Next Frame"]
    NextFrame --> SendFrame
    LastFrame -- "Yes" --> MaxLoops{"Reached\nMax Loops?"}
    MaxLoops -- "No" --> ResetPos["Reset Position\nIncrement Loop Count"]
    ResetPos --> SendFrame
    MaxLoops -- "Yes" --> LastItem{"Last Item\nin Sequence?"}
    LastItem -- "No" --> NextItem["Next Sequence Item"]
    NextItem --> SendFrame
    LastItem -- "Yes" --> SeqLoop{"Sequence\nLooping On?"}
    SeqLoop -- "Yes" --> ResetSeq["Reset Sequence"]
    ResetSeq --> PlayFirst
    SeqLoop -- "No" --> Stop["Stop Playback"]
```

Sources: [frameplaybackwindow.cpp:14-25](), [frameplaybackwindow.cpp:356-407](), [frameplaybackobject.cpp:26-96]()

## Loading Playback Data

The Frame Playback system allows loading data from two sources:

1. **Load File** - Load CAN frames from a saved file
2. **Load Live** - Create a snapshot of currently captured frames in the main window

Each loaded source becomes a sequence item in the playback queue. You can load multiple files and mix with live captures to create complex playback sequences.

```mermaid
sequenceDiagram
    participant User
    participant UI as "FramePlaybackWindow"
    participant Model as "Sequence Items"
    participant FileIO as "FrameFileIO"
    
    User->>UI: Click "Load File"
    UI->>FileIO: loadFrameFile()
    FileIO-->>UI: Return CANFrame data
    UI->>Model: Create new SequenceItem
    UI->>UI: Add to sequence table
    UI->>UI: Update ID filter list
    
    User->>UI: Click "Load Live"
    UI->>Model: Copy current frames from modelFrames
    UI->>Model: Create new SequenceItem
    UI->>UI: Add to sequence table
    UI->>UI: Update ID filter list
```

Sources: [frameplaybackwindow.cpp:514-574]()

## Playback Controls

The Frame Playback window provides several controls to manage playback:

| Control | Function | Related Method |
|---------|----------|----------------|
| Play Forward | Start playback in forward direction | `btnPlayClick()` |
| Play Reverse | Start playback in backward direction | `btnReverseClick()` |
| Pause | Pause the current playback | `btnPauseClick()` |
| Stop | Stop playback completely | `btnStopClick()` |
| Step Forward | Step one frame forward | `btnFwdOneClick()` |
| Step Backward | Step one frame backward | `btnBackOneClick()` |

The playback can be configured with several options:

1. **Playback Speed** - Controls the interval between frame sends (milliseconds)
2. **Burst Size** - Number of frames to send in each interval
3. **Use Original Timing** - Use the timestamps from the captured frames instead of fixed intervals
4. **Wait for Traffic** - Only start playback when CAN traffic is detected 
5. **Loop** - Loop the entire sequence when it reaches the end

Sources: [frameplaybackwindow.cpp:576-652](), [frameplaybackobject.cpp:186-291]()

## Thread-Based Implementation

One important aspect of the Frame Playback system is that the actual playback functionality runs in a separate thread from the UI. This design improves performance by:

1. Preventing UI freezing during playback operations
2. Allowing more precise timing control
3. Better utilizing multi-core CPUs

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant PB as "Playback Thread"
    participant CAN as "CAN Connection"
    
    UI->>PB: startPlaybackForward()
    activate PB
    
    loop Timer Interval
        PB->>PB: timerTriggered()
        PB->>PB: updatePosition()
        PB->>CAN: sendFrames(buffer)
        PB-->>UI: statusUpdate(position)
    end
    
    PB->>UI: EndOfFrameCache()
    deactivate PB
```

Sources: [frameplaybackobject.cpp:19-45](), [frameplaybackobject.h:22-29]()

## Frame Filtering

Each sequence item has its own set of ID filters, allowing you to select which frame IDs are sent during playback. The UI provides a list of all unique IDs in the sequence item with checkboxes to enable/disable each ID.

The filters can be saved to or loaded from a file for reuse:

```mermaid
flowchart TD
    FilterList["ID Filter List"] --> SaveFilter["Save Filter"]
    FilterList --> LoadFilter["Load Filter"]
    
    SaveFilter --> FilterFile[".ftl Filter File"]
    FilterFile --> LoadFilter
    
    subgraph "ID Filter Operations"
        SelectAll["Select All IDs"]
        SelectNone["Select No IDs"]
        SelectSpecific["Select Specific IDs"]
    end
    
    SelectAll --> FilterList
    SelectNone --> FilterList
    SelectSpecific --> FilterList
```

Sources: [frameplaybackwindow.cpp:175-286](), [frameplaybackwindow.cpp:314-338](), [frameplaybackwindow.cpp:692-710]()

## Playback Timing Modes

The Frame Playback system offers two timing modes:

1. **Manual Timing** - Uses fixed intervals controlled by:
   - **Playback Speed** - Time between bursts in milliseconds
   - **Burst Size** - Number of frames sent in each burst

2. **Original Timing** - Attempts to recreate the original timing from the captured frames:
   - Uses the timestamp differences between frames
   - More accurate representation of real traffic

When using original timing, the playback speed and burst controls are disabled since the system automatically calculates the timing based on the frame timestamps.

Sources: [frameplaybackobject.cpp:198-396](), [frameplaybackwindow.cpp:476-489]()

## Bus Selection

Frames can be sent to:
1. A specific CAN bus (0, 1, 2, etc.)
2. All buses simultaneously
3. The same bus as recorded in the frame data (From File option)

The bus selection affects how frames are transmitted during playback, allowing flexibility in testing different bus configurations.

```mermaid
flowchart LR
    FrameData["Frame Data"] --> BusSelection{"Bus Selection"}
    BusSelection -- "Specific Bus" --> SingleBus["Send to One Bus"]
    BusSelection -- "All Buses" --> MultiBus["Send to All Buses"]
    BusSelection -- "From File" --> OrigBus["Keep Original Bus"]
    
    SingleBus --> CANBus["CAN Bus System"]
    MultiBus --> CANBus
    OrigBus --> CANBus
```

Sources: [frameplaybackwindow.cpp:340-354](), [frameplaybackobject.cpp:37-60]()

## Implementation Details

The Frame Playback system is implemented as follows:

1. `FramePlaybackWindow` - UI class that:
   - Handles user interactions
   - Manages the sequence of items to play
   - Provides frame filtering capabilities

2. `FramePlaybackObject` - Backend class that:
   - Runs in a separate thread
   - Controls the timing of frame playback
   - Sends frames to the CAN bus
   - Manages playback state (position, direction, etc.)

3. `SequenceItem` - Data structure containing:
   - Frame data to play back
   - ID filters for the frames
   - Loop settings for the sequence item

The system uses Qt's signal/slot mechanism for communication between components, particularly between the UI thread and the playback thread.

Sources: [frameplaybackwindow.h:14-74](), [frameplaybackobject.h:30-100]()

## Status Updates and Feedback

During playback, the system provides continuous status updates to the user:
- Current position in the sequence
- Currently playing file/capture
- Visual indication of waiting status when applicable

These updates allow users to track playback progress and monitor the system state.

Sources: [frameplaybackwindow.cpp:410-438]()

---

# Page: CAN Sniffer

# CAN Sniffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [re/sniffer/SnifferDelegate.cpp](re/sniffer/SnifferDelegate.cpp)
- [re/sniffer/SnifferDelegate.h](re/sniffer/SnifferDelegate.h)
- [re/sniffer/snifferitem.cpp](re/sniffer/snifferitem.cpp)
- [re/sniffer/snifferitem.h](re/sniffer/snifferitem.h)
- [re/sniffer/sniffermodel.cpp](re/sniffer/sniffermodel.cpp)
- [re/sniffer/sniffermodel.h](re/sniffer/sniffermodel.h)
- [re/sniffer/snifferwindow.cpp](re/sniffer/snifferwindow.cpp)
- [re/sniffer/snifferwindow.h](re/sniffer/snifferwindow.h)
- [ui/snifferwindow.ui](ui/snifferwindow.ui)

</details>



## Purpose and Overview

The CAN Sniffer is a powerful real-time analysis tool in SavvyCAN that monitors CAN bus traffic and visualizes changes in data bytes and bits. It is designed to help identify patterns, detect changing values, and filter out uninteresting data changes to focus on meaningful signals. Unlike other analysis tools such as Frame Information Window ([Frame Analysis](#6.2)) or Graphing Window ([Data Visualization](#6.1)), the Sniffer focuses on visualizing bit-level changes and provides unique "notching" capabilities to identify and filter out noisy signals.

Sources: [re/sniffer/snifferwindow.cpp:1-166](), [re/sniffer/sniffermodel.cpp:1-27]()

## Key Features

- Real-time monitoring of CAN messages with ID-based organization
- Visualization of data changes (increasing/decreasing values)
- Bit-level data visualization option
- "Notching" functionality to mark and filter changing bits
- Automatic expiry of inactive CAN IDs (configurable)
- Fade effect for visually identifying inactive data bytes
- ID-based filtering system

Sources: [re/sniffer/snifferwindow.cpp:16-68](), [re/sniffer/sniffermodel.cpp:8-23](), [ui/snifferwindow.ui:1-306]()

## System Architecture

### Architecture Overview

```mermaid
classDiagram
    class SnifferWindow {
        -SnifferModel mModel
        -QTimer mGUITimer
        -QTimer mNotchTimer
        -update()
        -notchTick()
        -filter()
    }
    
    class SnifferModel {
        -QMap~quint32, SnifferItem*~ mMap
        -QMap~quint32, SnifferItem*~ mFilters
        -bool mFilter
        -notch()
        -unNotch()
        -update()
        -refresh()
    }
    
    class SnifferItem {
        -quint32 mID
        -struct fstCan mCurrent
        -struct fstCan mLast
        -struct fstCan mMarker
        -quint8 mNotch[8]
        -update()
        -notch()
        -updateMarker()
    }
    
    class SnifferDelegate {
        -paint()
        -sizeHint()
        -setFadeInactive()
    }
    
    class CANConManager {
        -framesReceived signal
    }
    
    SnifferWindow --> SnifferModel : owns
    SnifferWindow --> SnifferDelegate : uses
    SnifferModel "1" --> "*" SnifferItem : manages
    CANConManager --> SnifferModel : sends frames to
```

The Sniffer system follows a Model-View-Delegate pattern. The SnifferWindow hosts the UI and coordinates between the model and visual elements. The SnifferModel maintains the collection of SnifferItems (one per unique CAN ID) and processes incoming CAN frames. The SnifferDelegate handles the custom rendering of data bytes as bits when bit view is enabled.

Sources: [re/sniffer/snifferwindow.h:30-64](), [re/sniffer/sniffermodel.h:22-71](), [re/sniffer/snifferitem.h:23-54](), [re/sniffer/SnifferDelegate.h:6-26]()

### Data Flow

```mermaid
sequenceDiagram
    participant CANConManager
    participant SnifferModel
    participant SnifferItem
    participant SnifferWindow
    participant SnifferDelegate
    
    CANConManager->>SnifferModel: framesReceived signal with CANFrame vector
    loop For each frame
        SnifferModel->>SnifferModel: Check if ID exists in mMap
        alt ID doesn't exist
            SnifferModel->>SnifferItem: Create new SnifferItem
            SnifferModel->>SnifferModel: Add to mMap
            SnifferModel->>SnifferWindow: Signal idChange(id, true)
        else ID exists
            SnifferModel->>SnifferItem: update(frame, timeSequence, muteNotched)
        end
    end
    
    loop Every 200ms
        SnifferWindow->>SnifferModel: refresh()
        SnifferModel->>SnifferModel: Update data & remove expired items
        SnifferModel->>SnifferWindow: dataChanged signal
    end
    
    loop Every notchInterval ms
        SnifferWindow->>SnifferWindow: notchTick()
        SnifferWindow->>SnifferModel: updateNotchPoint()
        SnifferModel->>SnifferItem: updateMarker()
    end
    
    Note over SnifferWindow,SnifferDelegate: When "View Bits" is enabled
    SnifferWindow->>SnifferDelegate: Set as item delegate
    SnifferDelegate->>SnifferDelegate: Custom paint for bit visualization
```

This diagram illustrates how data flows through the Sniffer system, from CAN frame reception to visualization.

Sources: [re/sniffer/snifferwindow.cpp:123-126](), [re/sniffer/sniffermodel.cpp:317-335](), [re/sniffer/sniffermodel.cpp:245-278](), [re/sniffer/snifferwindow.cpp:168-189]()

## Core Components

### SnifferWindow

The SnifferWindow is the main UI component that hosts the table view showing CAN frames and control elements. It:

1. Initializes the UI and connects signals/slots
2. Sets up two timers:
   - mGUITimer (200ms) to refresh the display
   - mNotchTimer (configurable, default 750ms) for notch point updates
3. Manages the filter list of CAN IDs
4. Toggles between normal view and bit view

Key UI controls include:
- Notch/Unnotch buttons
- Mute notched bits option
- Notch interval configuration
- Expire interval configuration
- Never expire option
- Fade inactive bytes option
- View bits option
- ID filter list

Sources: [re/sniffer/snifferwindow.cpp:11-68](), [re/sniffer/snifferwindow.cpp:168-189](), [ui/snifferwindow.ui:5-303]()

### SnifferModel

The SnifferModel manages the data structures and processing of CAN frames. Its key responsibilities are:

1. Maintaining two maps of CAN IDs to SnifferItems:
   - mMap: All items
   - mFilters: Items passing the filter criteria
2. Processing incoming CAN frames via the update() slot
3. Handling expiry of inactive frames
4. Managing notching functionality
5. Implementing filter operations

The model tracks a time sequence counter that increments every refresh cycle (200ms) to help identify inactive data bytes.

Sources: [re/sniffer/sniffermodel.cpp:8-35](), [re/sniffer/sniffermodel.cpp:317-335](), [re/sniffer/sniffermodel.cpp:245-278]()

### SnifferItem

Each SnifferItem represents a unique CAN ID on the bus and tracks:

1. Current and previous frame data
2. Change markers that accumulate changing bits over time
3. "Notch" patterns to mask out uninteresting changes
4. Timing information (delta, frequency) 

The item class provides the core functionality for detecting and tracking changes in data bytes.

Sources: [re/sniffer/snifferitem.cpp:6-26](), [re/sniffer/snifferitem.cpp:111-147](), [re/sniffer/snifferitem.h:23-54]()

### SnifferDelegate

The SnifferDelegate provides custom rendering for data bytes when "View Bits" is enabled. It:

1. Renders each byte as 8 individual bits
2. Color-codes bits based on their state:
   - Black for stable 1 bits
   - White for stable 0 bits
   - Green for bits that changed from 0 to 1
   - Red for bits that changed from 1 to 0
   - Gray for notched bits
3. Implements fade effect for inactive bytes when enabled

Sources: [re/sniffer/SnifferDelegate.cpp:8-29](), [re/sniffer/SnifferDelegate.cpp:42-120]()

## Key Features in Detail

### Notching System

The notching system is a unique feature that helps identify and filter out noisy or uninteresting signals. It works as follows:

1. As CAN frames arrive, each SnifferItem tracks which bits change between successive frames
2. These changes are accumulated in a "marker" for approximately 200ms
3. When the user clicks "Notch", all currently marked changing bits are added to the notch pattern
4. Notched bits are displayed in gray and can be muted from change detection
5. The notch pattern is maintained per data byte, allowing selective filtering

The notching feature is particularly useful for identifying truly meaningful changes on busy CAN buses where some bits are constantly toggling (like counters or checksums).

```mermaid
flowchart TD
    A["Incoming CAN Frame"] --> B["Update SnifferItem"]
    B --> C["XOR current and previous\ndata to detect changes"]
    C --> D["Accumulate changed bits\nin marker"]
    
    E["User clicks Notch"] --> F["For each SnifferItem"]
    F --> G["Copy marker to notch pattern"]
    
    H["Next CAN frame arrives"] --> I["Compare with previous\nignoring notched bits"]
    
    J["Periodic updateMarker()"] --> K["Reset marker\nprep for next cycle"]
```

Sources: [re/sniffer/snifferitem.cpp:158-167](), [re/sniffer/sniffermodel.cpp:338-352](), [re/sniffer/snifferitem.cpp:143-144]()

### Data Expiry and Inactivity Tracking

The Sniffer can automatically remove CAN IDs that have not been seen for a configurable period:

1. Each SnifferItem has an elapsed timer that resets when a new frame arrives
2. During periodic refresh, the model checks each item's elapsed time
3. Items exceeding the expire interval are removed unless "Never Expire" is enabled
4. The "Fade inactive bytes" option causes data bytes to fade based on how long since they last changed

This helps keep the display focused on active traffic and makes it easier to spot intermittent signals.

Sources: [re/sniffer/sniffermodel.cpp:245-278](), [re/sniffer/SnifferDelegate.cpp:110-111]()

### Bit-Level Visualization

When "View Bits" is enabled:

1. The standard delegate is replaced with SnifferDelegate
2. Each data byte is rendered as 8 individual bits in a grid
3. Bits are color-coded to show their state and changes
4. The numeric value is still displayed beneath the bit grid

This provides much more detailed insight into exactly which bits are changing within each byte.

| View Mode | Rendering | Details |
|-----------|-----------|---------|
| Normal    | Hex values with color-coded cells | Shows byte-level changes |
| Bit View  | 8×1 grid of bits with color coding + hex value | Shows bit-level changes |

Sources: [re/sniffer/snifferwindow.cpp:52-65](), [re/sniffer/SnifferDelegate.cpp:42-120]()

### ID Filtering

The Sniffer includes a filtering system:

1. All detected CAN IDs appear in a list on the right panel
2. Each ID can be individually checked/unchecked
3. "All" and "None" buttons provide quick filtering options
4. When filtering is active, only selected IDs are displayed

This helps focus the analysis on specific message types of interest.

Sources: [re/sniffer/snifferwindow.cpp:202-245](), [re/sniffer/sniffermodel.cpp:281-310]()

## Usage Examples

### Identifying Signal Patterns

The CAN Sniffer is particularly useful for:

1. Identifying which bits change in response to specific vehicle actions
2. Determining message timing patterns (through delta/frequency values)
3. Filtering out noise to focus on meaningful signals
4. Discovering signal encoding patterns by observing bit changes

### Workflow Example

A typical workflow using the Sniffer:

1. Open the Sniffer window and observe active CAN traffic
2. Identify potentially interesting CAN IDs and filter to focus on them
3. Watch for data changes as vehicle conditions change
4. Use "Notch" to mark and filter out regularly changing bits (like counters)
5. Enable "View Bits" for detailed analysis of which specific bits are changing
6. Use this information to identify meaningful signals for further analysis in other tools

## Technical Details

### Update Cycle

The Sniffer operates on multiple update cycles:

1. Frame reception (asynchronous): Processes incoming CAN frames immediately
2. GUI refresh (200ms): Updates the display and handles expired items
3. Notch cycle (configurable, default 750ms): Updates markers for bit change tracking

The GUI refresh rate (200ms) balances responsiveness with CPU usage, while the notch cycle is longer to allow human perception of changes.

Sources: [re/sniffer/snifferwindow.cpp:37-42](), [re/sniffer/sniffermodel.cpp:245-246]()

### Data Storage Structure

```mermaid
classDiagram
    class SnifferModel {
        -QMap~quint32, SnifferItem*~ mMap
        -QMap~quint32, SnifferItem*~ mFilters
    }
    
    class SnifferItem {
        -quint32 mID
        -fstCan mCurrent
        -fstCan mLast
        -fstCan mMarker
        -fstCan mLastMarker
        -quint8 mNotch[8]
    }
    
    class fstCan {
        +quint8 data[8]
        +quint32 dataTimestamp[8]
        +int len
    }
    
    SnifferModel "1" --> "*" SnifferItem : contains
    SnifferItem --> fstCan : uses
```

The model uses a QMap with CAN IDs as keys and SnifferItems as values. Each SnifferItem maintains several data structures:
- Current and previous frame data
- Markers for bit changes
- Notch patterns
- Timestamps for each data byte

Sources: [re/sniffer/sniffermodel.h:62-70](), [re/sniffer/snifferitem.h:8-54]()

## Integration with SavvyCAN

The CAN Sniffer integrates with the rest of SavvyCAN by:

1. Receiving frames from the CANConManager
2. Using standard UI elements and settings
3. Providing a complementary view to other analysis tools

It's particularly useful as a first step in analysis before using more targeted tools like the graphing window or DBC signal mapping.

Sources: [re/sniffer/snifferwindow.cpp:123-128]()

---

# Page: Protocol Support

# Protocol Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bus_protocols/isotp_handler.cpp](bus_protocols/isotp_handler.cpp)
- [bus_protocols/isotp_handler.h](bus_protocols/isotp_handler.h)
- [bus_protocols/isotp_message.h](bus_protocols/isotp_message.h)
- [bus_protocols/uds_handler.cpp](bus_protocols/uds_handler.cpp)
- [bus_protocols/uds_handler.h](bus_protocols/uds_handler.h)
- [can_trigger_structs.h](can_trigger_structs.h)
- [framesenderobject.cpp](framesenderobject.cpp)
- [framesenderobject.h](framesenderobject.h)
- [framesenderwindow.cpp](framesenderwindow.cpp)
- [framesenderwindow.h](framesenderwindow.h)
- [main.cpp](main.cpp)
- [mainsettingsdialog.h](mainsettingsdialog.h)
- [re/isotp_interpreterwindow.cpp](re/isotp_interpreterwindow.cpp)
- [re/isotp_interpreterwindow.h](re/isotp_interpreterwindow.h)
- [re/udsscanwindow.cpp](re/udsscanwindow.cpp)
- [re/udsscanwindow.h](re/udsscanwindow.h)
- [ui/framesenderwindow.ui](ui/framesenderwindow.ui)
- [ui/isotp_interpreterwindow.ui](ui/isotp_interpreterwindow.ui)
- [ui/mainwindow.ui](ui/mainwindow.ui)
- [ui/udsscanwindow.ui](ui/udsscanwindow.ui)

</details>



This page documents the higher-level protocol support in SavvyCAN, which builds upon the basic CAN frame handling to provide analysis and interaction with automotive protocols. SavvyCAN supports ISO-TP (ISO 15765-2) for sending messages larger than 8 bytes, UDS (Unified Diagnostic Services) for diagnostic communication, and features a powerful Frame Sender for automated frame transmission.

## Protocol Hierarchy

SavvyCAN's protocol support is organized in a layered architecture, where higher-level protocols build upon lower-level ones.

```mermaid
graph TD
    subgraph "Protocol Layers"
        rawCAN["CAN Frames"]
        isoTP["ISO-TP (ISO 15765-2)"]
        uds["UDS (ISO 14229)"]
        frameSender["Frame Sender"]
        
        rawCAN --> isoTP
        isoTP --> uds
        rawCAN --> frameSender
    end
    
    subgraph "SavvyCAN Components"
        isotpHandler["ISOTP_HANDLER"]
        udsHandler["UDS_HANDLER"]
        frameSenderWin["FrameSenderWindow"]
        isotpWindow["ISOTP_InterpreterWindow"]
        udsScanner["UDSScanWindow"]
        
        isotpHandler --- isoTP
        udsHandler --- uds
        frameSenderWin --- frameSender
        isotpWindow --- isoTP
        udsScanner --- uds
    end
```

Sources: [re/isotp_interpreterwindow.cpp:1-45](). [bus_protocols/uds_handler.cpp:1-18](), [framesenderwindow.cpp:1-25]()

## ISO-TP Protocol Support

ISO-TP (ISO 15765-2) is a transport protocol that allows sending messages larger than the 8-byte limit of standard CAN frames by splitting them into multiple frames and reassembling them at the receiver.

### ISO-TP Message Types and Flow

```mermaid
graph TD
    subgraph "ISO-TP Message Types"
        SF["Single Frame (SF)"]
        FF["First Frame (FF)"]
        CF["Consecutive Frame (CF)"]
        FC["Flow Control (FC)"]
    end
    
    subgraph "Message Flow"
        Sender["Sender"] 
        Receiver["Receiver"]
        
        Sender -->|"Single Frame (≤7 bytes)"| Receiver
        
        Sender -->|"First Frame (>7 bytes)"| Receiver
        Receiver -->|"Flow Control"| Sender
        Sender -->|"Consecutive Frames"| Receiver
    end
```

The `ISOTP_HANDLER` class manages ISO-TP message processing, handling four frame types:

| Frame Type | Purpose | Format |
|------------|---------|--------|
| Single Frame (SF) | Complete message in one frame (≤7 bytes) | [0] = 0x0N (N = length) |
| First Frame (FF) | First frame of multi-frame message | [0] = 0x1N, [1] = length |
| Consecutive Frame (CF) | Subsequent frames in sequence | [0] = 0x2N (N = sequence number) |
| Flow Control (FC) | Controls multi-frame transmission | [0] = 0x3N (N = control type) |

Sources: [bus_protocols/isotp_handler.cpp:18-203]()

### ISO-TP Handler Implementation

The `ISOTP_HANDLER` class provides:

1. **Reception:** Processes incoming CAN frames and reassembles ISO-TP messages
2. **Transmission:** Splits large messages into appropriate ISO-TP frames
3. **Configuration options:**
   - Extended addressing mode
   - Flow control settings
   - Processing filters

```mermaid
classDiagram
    class ISOTP_HANDLER {
        -messageBuffer: QHash~uint32_t, ISOTP_MESSAGE~
        -sendingFrames: QList~CANFrame~
        -useExtendedAddressing: bool
        -waitingForFlow: bool
        +setExtendedAddressing(mode: bool)
        +setReception(mode: bool)
        +sendISOTPFrame(bus: int, ID: int, data: QByteArray)
        +setProcessAll(state: bool)
        +setFlowCtrl(state: bool)
        -processFrame(frame: const CANFrame&)
        -checkNeedFlush(ID: uint64_t)
    }
    
    class ISOTP_MESSAGE {
        +reportedLength: int
        +lastSequence: int
        +isMultiframe: bool
    }
    
    ISOTP_HANDLER ..> ISOTP_MESSAGE : creates/processes
```

Sources: [bus_protocols/isotp_handler.h:13-56](), [bus_protocols/isotp_handler.cpp:4-404](), [bus_protocols/isotp_message.h:1-18]()

### Using the ISO-TP Interpreter

The ISO-TP Interpreter window (`ISOTP_InterpreterWindow` class) provides a user interface for:

1. Viewing ISO-TP messages extracted from CAN frames
2. Filtering messages by ID
3. Viewing detailed information about each message
4. Saving ISO-TP messages to a file

The interpreter can process both live CAN traffic and previously captured frames.

Sources: [re/isotp_interpreterwindow.cpp:7-364](), [ui/isotp_interpreterwindow.ui:1-132]()

## UDS Protocol Support

Unified Diagnostic Services (UDS, ISO 14229) is a diagnostic protocol built on top of ISO-TP that standardizes diagnostic communication with automotive ECUs.

### UDS Message Structure

```mermaid
graph TD
    subgraph "UDS Message Structure"
        ISO-TP["ISO-TP Frame"]
        service["Service ID (1 byte)"]
        subfunction["Sub-function (optional)"]
        parameters["Parameters (optional)"]
        
        ISO-TP --> service
        service --> subfunction
        subfunction --> parameters
    end
    
    subgraph "Response Types"
        positive["Positive Response (0x40 + Service ID)"]
        negative["Negative Response (0x7F)"]
    end
```

### UDS Services

SavvyCAN supports a wide range of UDS services, including:

| Service ID | Name | Description |
|------------|------|-------------|
| 0x10 | Diagnostic Session Control | Switches the ECU to different diagnostic sessions |
| 0x11 | ECU Reset | Requests reset of an ECU |
| 0x14 | Clear Diagnostic Trouble Codes | Clears stored DTCs |
| 0x19 | Read Diagnostic Trouble Codes | Reads stored DTCs |
| 0x22 | Read Data By Identifier | Reads data values from an ECU |
| 0x23 | Read Memory By Address | Reads memory from specific address |
| 0x27 | Security Access | Authenticates with the ECU |
| 0x28 | Communication Control | Controls ECU communication |
| 0x2E | Write Data By Identifier | Writes data to an ECU |
| 0x2F | Input/Output Control | Controls I/O operations |
| 0x31 | Routine Control | Controls execution of ECU routines |
| 0x3E | Tester Present | Keeps diagnostic session active |

Sources: [bus_protocols/uds_handler.cpp:43-94]()

### UDS Handler Implementation

The `UDS_HANDLER` class builds on the ISO-TP handler and provides:

1. Conversion of ISO-TP messages to UDS messages
2. Interpretation of UDS service and response codes
3. Detailed analysis of UDS message content
4. Support for sending UDS requests

```mermaid
classDiagram
    class UDS_HANDLER {
        -isoHandler: ISOTP_HANDLER*
        +tryISOtoUDS(msg: ISOTP_MESSAGE, result: bool*): UDS_MESSAGE
        +sendUDSFrame(msg: const UDS_MESSAGE&)
        +getServiceShortDesc(service: int): QString
        +getDetailedMessageAnalysis(msg: const UDS_MESSAGE&): QString
    }
    
    class UDS_MESSAGE {
        +service: int
        +subFunc: int
        +subFuncLen: int
        +isErrorReply: bool
    }
    
    class ISOTP_HANDLER {
    }
    
    UDS_HANDLER --> ISOTP_HANDLER : uses
    UDS_HANDLER ..> UDS_MESSAGE : creates/processes
    UDS_MESSAGE --|> ISOTP_MESSAGE : extends
```

Sources: [bus_protocols/uds_handler.h:84-125](), [bus_protocols/uds_handler.cpp:164-354]()

### UDS Scanner

The UDS Scanner feature (`UDSScanWindow` class) allows automated testing of ECU diagnostic capabilities:

1. Scan for UDS services across multiple ECU IDs
2. Test various subfunctions for supported services
3. Save and load scan configurations
4. Detailed reporting of responses

The scanner supports various scan types:

- Tester Present
- Session Control
- Communication Control
- ECU Reset
- Read/Clear DTCs
- Security Access
- Read by ID/Address
- I/O Control
- Routine Control
- Custom UDS

Sources: [re/udsscanwindow.cpp:10-42](), [re/udsscanwindow.h:13-28](), [ui/udsscanwindow.ui:1-645]()

## Frame Sender

The Frame Sender provides a powerful system for sending custom CAN frames with sophisticated triggering and modification capabilities.

### Frame Sender Architecture

```mermaid
graph TD
    subgraph "Frame Sender Components"
        UI["FrameSenderWindow"]
        sendData["FrameSendData"]
        triggers["Triggers"]
        modifiers["Modifiers"]
        CANConManager["CANConManager"]
    end
    
    UI -->|"configures"| sendData
    sendData -->|"contains"| triggers
    sendData -->|"contains"| modifiers
    sendData -->|"sends via"| CANConManager
    CANConManager -->|"to CAN bus"| Bus["CAN Bus"]
    Bus -->|"responses"| CANConManager
    CANConManager -->|"triggers"| triggers
```

Sources: [framesenderwindow.cpp:19-52](), [framesenderwindow.h:19-31]()

### Triggering System

The Frame Sender uses a flexible triggering system that can initiate frame transmission based on various conditions:

| Trigger Type | Description | Example |
|--------------|-------------|---------|
| Time-based | Send at regular intervals | `100MS` (every 100ms) |
| Count-based | Send a specific number of times | `5X` (send 5 times) |
| ID-based | Send when specific ID is received | `ID0x123` (when ID 0x123 is seen) |
| Bus-based | Only trigger on specific bus | `BUS1` (only on CAN bus 1) |
| Signal-based | Trigger on signal values | `SIG[EngineSpeed;1200]` (when EngineSpeed = 1200) |
| Combined | Multiple conditions | `ID0x123 100MS 5X` (when ID 0x123 seen, send every 100ms, 5 times) |

Frame triggers are processed in the `handleTick()` method, which checks each enabled trigger and sends frames when conditions are met.

Sources: [framesenderwindow.cpp:522-573](), [can_trigger_structs.h:9-34]()

### Modifiers System

The modifier system allows dynamic modification of frame data before sending:

```mermaid
graph LR
    subgraph "Modifier Processing"
        original["Original Frame"]
        operation["Modifier Operations"]
        modified["Modified Frame"]
        
        original --> operation
        operation --> modified
    end
    
    subgraph "Operation Types"
        math["Mathematical (+ - * / %)"]
        logical["Logical (& | ^)"]
    end
    
    subgraph "Operand Sources"
        const["Constants"]
        frameData["Other Frame Data"]
        self["Self Reference"]
    end
```

Modifiers consist of operations like:
- `D0=D0+1` (increment byte 0)
- `D1=ID:0x123:D2` (copy byte 2 from frame 0x123 to byte 1)
- `D3=D1&0xF0` (bitwise AND)
- `[SignalName]=45` (set signal to specific value)

The modification process is handled in the `doModifiers()` method, which applies configured operations to frame data before sending.

Sources: [framesenderwindow.cpp:580-636](), [can_trigger_structs.h:36-83]()

### Frame Definition Storage

Frame definitions can be saved to and loaded from files with a `.fsd` (Frame Sender Definition) extension. Each frame definition includes:
- Frame ID, bus, and length
- Data payload
- Extended/Remote frame flags
- Trigger configurations
- Modifier settings

This allows creating and sharing complex frame sending scenarios.

Sources: [framesenderwindow.cpp:298-394]()

## Protocol Integration

The protocol systems are integrated into SavvyCAN's UI through specialized windows:

- **ISO-TP Interpreter Window** - Accessible from the "RE Tools" menu as "ISO-TP Decoder"
- **UDS Scanner** - Accessible from the "Send Frames" menu as "UDS Scanner"
- **Frame Sender** - Accessible from the "Send Frames" menu as "Custom"

The protocol handlers can be combined, for example:
- The UDS Scanner uses the UDS Handler for sending and receiving UDS messages
- The UDS Handler uses the ISO-TP Handler for transport
- The ISO-TP Interpreter can pass messages to the UDS Handler for higher-level analysis

```mermaid
graph TD
    mainwindow["MainWindow"]
    canframem["CANFrameModel"]
    canConman["CANConManager"]
    
    mainwindow --> isotpwin["ISOTP_InterpreterWindow"]
    mainwindow --> udswin["UDSScanWindow"]
    mainwindow --> fswin["FrameSenderWindow"]
    
    isotpwin --> isotphand["ISOTP_HANDLER"]
    isotpwin --> udshand["UDS_HANDLER"]
    udswin --> udshand
    fswin --> canConman
    
    udshand --> isotphand
    isotphand --> canConman
    canConman --> canframem
    
    canframem -->|"frames"| isotphand
    canframem -->|"frames"| fswin
```

Sources: [ui/mainwindow.ui:399-417](), [re/isotp_interpreterwindow.cpp:14-26](), [re/udsscanwindow.cpp:26-40](), [bus_protocols/uds_handler.cpp:177-183]()

## Conclusion

SavvyCAN's protocol support provides a comprehensive toolkit for working with automotive diagnostic protocols. By layering higher-level protocols (UDS) on transport protocols (ISO-TP) on the basic CAN protocol, it enables sophisticated diagnosis, testing, and simulation of automotive networks.

These protocol handlers make SavvyCAN suitable for advanced automotive tasks such as:

1. ECU diagnostics and troubleshooting
2. Reverse engineering vehicle networks
3. Testing ECU responses to diagnostic requests
4. Simulating ECUs in a development environment

Users can start with the basic ISO-TP Interpreter to examine message structure, then progress to UDS scanning to discover available services, and finally use the Frame Sender to create custom test sequences.

---

# Page: Frame Sending

# Frame Sending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [can_trigger_structs.h](can_trigger_structs.h)
- [framesenderobject.cpp](framesenderobject.cpp)
- [framesenderobject.h](framesenderobject.h)
- [framesenderwindow.cpp](framesenderwindow.cpp)
- [framesenderwindow.h](framesenderwindow.h)
- [main.cpp](main.cpp)
- [mainsettingsdialog.h](mainsettingsdialog.h)
- [ui/framesenderwindow.ui](ui/framesenderwindow.ui)
- [ui/mainwindow.ui](ui/mainwindow.ui)

</details>



## Purpose and Scope

The Frame Sending system allows users to create, configure, and send custom CAN frames on connected CAN buses. This system supports both one-time and periodic transmission of frames, and includes powerful capabilities for triggering frames based on specific conditions and modifying frame data dynamically.

This page covers the Frame Sender window interface, trigger configuration, frame data modification, and the underlying technical implementation. For frame playback of existing captured data, see [Frame Playback](#6.4).

Sources: [framesenderwindow.h:33-82](), [framesenderobject.h:15-81]()

## System Overview

The Frame Sending system consists of three main components:

```mermaid
flowchart TD
    subgraph "User Interface"
        FSW["FrameSenderWindow"]
    end
    
    subgraph "Data Model"
        FSD["FrameSendData"]
        Trigger["Trigger"]
        Modifier["Modifier"]
    end
    
    subgraph "Processing Layer"
        FSO["FrameSenderObject"]
    end
    
    subgraph "Connection Layer"
        CCM["CANConManager"]
    end
    
    FSW --> FSD
    FSW --> Trigger
    FSW --> Modifier
    FSO --> FSD
    FSO --> CCM
    CCM --> CANBus["CAN Bus Hardware"]
```

The Frame Sender allows configuration of frame data, periodic transmission timing, conditional triggers based on received frames, and dynamic data modification. These settings can be saved to files for reuse.

Sources: [framesenderwindow.cpp:19-50](), [framesenderobject.cpp:4-11](), [can_trigger_structs.h:86-93]()

## Frame Sender Window

The Frame Sender window provides a grid-based interface for configuring CAN frames:

![Frame Sender Window](https://raw.githubusercontent.com/wiki/collin80/SavvyCAN/images/frame_sender.png)

### Grid Columns

The grid has the following columns:

| Column | Description |
|--------|-------------|
| En | Enable/disable sending this frame |
| Bus | CAN bus to send on |
| ID | CAN ID in hex |
| MsgName | DBC message name (looked up automatically) |
| Len | Frame data length |
| Ext | Use extended (29-bit) frame format |
| Rem | Send as remote frame |
| Data | Frame data in hex (space separated) |
| Trigger | Trigger conditions that cause frame to send |
| Modifications | Rules for modifying data before sending |
| Count | Number of times frame has been sent |

Double-clicking a cell allows editing its value, with special handling for the Trigger column which opens a dedicated dialog.

Sources: [framesenderwindow.cpp:52-69](), [ui/framesenderwindow.ui:17-23]()

## Basic Frame Configuration

To set up a basic frame:

1. Enter values in the Bus, ID, and Len columns
2. Enter the data bytes in the Data column as hex values separated by spaces
3. Check Ext if using 29-bit IDs
4. Check Rem if sending a Remote Frame (which has no data)
5. Check En to enable the frame for sending

Each row in the grid creates a `FrameSendData` object containing:
- The frame properties (ID, data, length, etc.)
- Trigger settings controlling when it's sent
- Modifier rules for dynamic data changes
- Running count of transmissions

The system automatically adds a blank row at the end of the grid for adding new frames.

Sources: [framesenderwindow.cpp:99-133](), [can_trigger_structs.h:86-93]()

## Trigger System

Triggers define when frames should be sent. They support:

- Time-based periodic sending
- Event-based sending when specific frames are received
- Signal-based triggering when specific values appear
- Count limiting to control how many frames are sent

```mermaid
classDiagram
    class Trigger {
        +bool readyCount
        +int ID
        +int milliseconds
        +int msCounter
        +int maxCount
        +int currCount
        +int bus
        +triggerMask
        +sigName
        +sigValueDbl
    }
    
    class TriggerMask {
        <<enumeration>>
        TRG_ID = 1
        TRG_MS = 2
        TRG_COUNT = 4
        TRG_BUS = 8
        TRG_SIGNAL = 16
        TRG_SIGVAL = 32
    }
    
    Trigger -- TriggerMask
```

### Trigger Syntax

Triggers use the following syntax in the Trigger column:

| Syntax | Description | Example |
|--------|-------------|---------|
| `ID0x123` | Trigger when frame ID 0x123 is received | `ID0x123` |
| `500MS` | Send every 500 milliseconds | `500MS` |
| `10X` | Send maximum of 10 frames | `10X` |
| `BUS0` | Only trigger on messages from bus 0 | `BUS0` |
| `SIG[name;value]` | Trigger when a signal has a specific value | `SIG[Engine_RPM;1500]` |

Multiple trigger conditions can be combined with commas:
`ID0x123,500MS,10X,BUS0` - Send when ID 0x123 is received on bus 0, with 500ms delay, max 10 times

Double-click the Trigger column to open a dialog for easier configuration.

Sources: [framesenderwindow.cpp:799-899](), [can_trigger_structs.h:9-17](), [can_trigger_structs.h:20-34]()

### Trigger Processing

The system processes triggers in two main ways:

1. Timer-based: A precision timer fires repeatedly to check time-based triggers
2. Frame-based: Incoming frames are checked against ID/signal triggers

When a trigger condition is met, the frame is either sent immediately or its "ready to send" flag is set for the next timer cycle.

Sources: [framesenderwindow.cpp:522-573](), [framesenderobject.cpp:149-218](), [framesenderwindow.cpp:185-267]()

## Modifier System

Modifiers allow dynamic changes to frame data before sending. This enables implementing counters, checksums, or adjustments based on other traffic.

```mermaid
classDiagram
    class Modifier {
        +int destByte
        +String signalName
        +List~ModifierOp~ operations
    }
    
    class ModifierOp {
        +ModifierOperand first
        +ModifierOperand second
        +ModifierOperationType operation
    }
    
    class ModifierOperand {
        +int ID
        +int bus
        +int databyte
        +bool notOper
        +String signalName
    }
    
    class ModifierOperationType {
        <<enumeration>>
        ADDITION
        SUBTRACTION
        MULTIPLICATION
        DIVISION
        AND
        OR
        XOR
        MOD
    }
    
    Modifier --> "many" ModifierOp
    ModifierOp --> "2" ModifierOperand
    ModifierOp --> ModifierOperationType
```

### Modifier Syntax

Modifiers use the following syntax in the Modifications column:

| Syntax | Description | Example |
|--------|-------------|---------|
| `D0=D0+1` | Increment data byte 0 | `D0=D0+1` |
| `D1=5` | Set data byte 1 to 5 | `D1=5` |
| `D3=ID0x200:D2` | Copy data byte 2 from frame 0x200 to data byte 3 | `D3=ID0x200:D2` |
| `D4=D2&0xF0` | Bitwise AND data byte 2 with 0xF0, store in data byte 4 | `D4=D2&0xF0` |

Multiple operations can be combined with commas:
`D0=D0+1,D7=D7^0xFF` - Increment D0 and flip all bits in D7

Sources: [framesenderwindow.cpp:684-798](), [can_trigger_structs.h:43-51](), [can_trigger_structs.h:54-64](), [can_trigger_structs.h:67-82]()

### Modifier Processing

When a frame is triggered to send:

1. The system processes each modifier in sequence
2. For each modifier, all operations are executed
3. Results are written to the specified data bytes
4. The modified frame is then sent

A shadow register is used to accumulate results when multiple operations are chained together.

Sources: [framesenderwindow.cpp:580-637](), [framesenderobject.cpp:359-416]()

## Advanced Features

### File Operations

Frame configurations can be saved and loaded using the .fsd (Frame Sender Definition) file format:

- **Save Grid**: Saves current configuration to a file
- **Load to Grid**: Loads a previously saved configuration
- **Clear Grid**: Removes all configured frames
- **Enable/Disable All**: Quickly toggle all frames on or off

Sources: [framesenderwindow.cpp:298-394](), [framesenderwindow.cpp:269-296]()

### Frame Cache

The system maintains a cache of the most recently received frames, allowing modifier operations to access values from other traffic on the bus. This enables creating frames that respond to or depend on other data.

```mermaid
sequenceDiagram
    participant CAN as "CAN Bus"
    participant FSW as "FrameSenderWindow"
    participant Cache as "Frame Cache"
    participant Trigger as "Trigger System"
    participant Modifier as "Modifier System"
    
    CAN->>FSW: New frame received
    FSW->>Cache: Update cached frame
    FSW->>Trigger: Check if triggers match
    Note over Trigger: If trigger conditions met
    Trigger->>Modifier: Process modifiers
    Note over Modifier: Lookup values from cache if needed
    Modifier->>CAN: Send modified frame
```

Sources: [framesenderwindow.cpp:135-151](), [framesenderwindow.cpp:670-676](), [framesenderobject.cpp:220-268]()

## Technical Implementation

### Timing System

The Frame Sender uses a precision timer with 1ms nominal interval to:

1. Track elapsed time for time-based triggers
2. Process ready-to-send frames
3. Handle batched sending of multiple frames

The actual timing is controlled by measuring elapsed nanoseconds between timer events to ensure accuracy even when the timer doesn't fire exactly as scheduled.

Sources: [framesenderwindow.cpp:30-32](), [framesenderwindow.cpp:522-573](), [framesenderobject.cpp:22-24](), [framesenderobject.cpp:149-218]()

### Thread Safety

The Frame Sender uses mutex locking to protect data access during:

1. Timer events processing triggers and sending frames
2. Incoming frame processing
3. UI updates

This ensures consistency when multiple triggers fire simultaneously or when frames are being modified and sent while new configuration is being entered.

Sources: [framesenderwindow.cpp:525-572](), [framesenderobject.cpp:155-213]()

### Integration with CAN System

Frames are sent using the `CANConManager` singleton, which routes them to the appropriate physical CAN bus connection. The Frame Sender can send to any active CAN connection configured in SavvyCAN.

Sources: [framesenderwindow.cpp:258](), [framesenderobject.cpp:211]()

## Summary

The Frame Sending system is a powerful tool for:
- Sending custom CAN frames manually or automatically
- Creating complex trigger conditions
- Dynamically modifying frame data based on other traffic
- Testing and simulating CAN devices

It integrates closely with other SavvyCAN features like DBC file handling to provide context-aware frame creation and processing.

---

# Page: ISOTP Protocol

# ISOTP Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bus_protocols/isotp_handler.cpp](bus_protocols/isotp_handler.cpp)
- [bus_protocols/isotp_handler.h](bus_protocols/isotp_handler.h)
- [bus_protocols/isotp_message.h](bus_protocols/isotp_message.h)
- [bus_protocols/uds_handler.cpp](bus_protocols/uds_handler.cpp)
- [bus_protocols/uds_handler.h](bus_protocols/uds_handler.h)
- [re/isotp_interpreterwindow.cpp](re/isotp_interpreterwindow.cpp)
- [re/isotp_interpreterwindow.h](re/isotp_interpreterwindow.h)
- [ui/isotp_interpreterwindow.ui](ui/isotp_interpreterwindow.ui)

</details>



## Purpose and Scope

This document describes the implementation of the ISO 15765-2 Transport Protocol (ISO-TP) in SavvyCAN. ISO-TP is a communication protocol that runs on top of CAN bus, allowing for the transmission of messages larger than the standard 8-byte CAN frame payload. The protocol is essential for automotive diagnostics and serves as the foundation for higher-level protocols like UDS (Unified Diagnostic Services). For information about UDS implementation in SavvyCAN, see [UDS Protocol](#7.3).

Sources: [bus_protocols/isotp_handler.h:1-56](), [bus_protocols/isotp_handler.cpp:1-404]()

## Architecture

The ISO-TP implementation in SavvyCAN consists of several key components that work together to process, assemble, and manage ISO-TP messages.

```mermaid
classDiagram
    class ISOTP_HANDLER {
        -messageBuffer: QHash~uint32_t, ISOTP_MESSAGE~
        -useExtendedAddressing: bool
        -isReceiving: bool
        -waitingForFlow: bool
        -processAll: bool
        -issueFlowMsgs: bool
        +setReception(bool mode)
        +sendISOTPFrame(int bus, int ID, QByteArray data)
        +processFrame(const CANFrame &frame)
        +setExtendedAddressing(bool mode)
        +setFlowCtrl(bool state)
        +addFilter(int, uint32_t, uint32_t)
    }
    
    class ISOTP_MESSAGE {
        +reportedLength: int
        +lastSequence: int
        +isMultiframe: bool
    }
    
    class CANFrame {
        +frameId(): uint32_t
        +payload(): QByteArray
        +timeStamp(): QCanBusFrame::TimeStamp
    }
    
    class UDS_HANDLER {
        -isoHandler: ISOTP_HANDLER*
        -isReceiving: bool
        +tryISOtoUDS(ISOTP_MESSAGE, bool*): UDS_MESSAGE
        +gotISOTPFrame(ISOTP_MESSAGE)
        +sendUDSFrame(const UDS_MESSAGE&)
    }
    
    class ISOTP_InterpreterWindow {
        -decoder: ISOTP_HANDLER*
        -udsDecoder: UDS_HANDLER*
        -messages: QVector~ISOTP_MESSAGE~
        +newISOMessage(ISOTP_MESSAGE)
        +showDetailView()
    }
    
    ISOTP_MESSAGE --|> CANFrame : extends
    ISOTP_HANDLER --> ISOTP_MESSAGE : creates
    UDS_HANDLER --> ISOTP_HANDLER : uses
    ISOTP_InterpreterWindow --> ISOTP_HANDLER : uses
    ISOTP_InterpreterWindow --> UDS_HANDLER : uses
```

The key components are:

1. **ISOTP_HANDLER**: Core class that processes CAN frames, handles message segmentation/reassembly, and manages flow control.

2. **ISOTP_MESSAGE**: Extends the CANFrame class with ISO-TP specific properties like total message length and sequence tracking.

3. **UDS_HANDLER**: Higher-level protocol handler that uses ISO-TP messages to implement the UDS protocol.

4. **ISOTP_InterpreterWindow**: UI component that displays and allows interaction with decoded ISO-TP messages.

Sources: [bus_protocols/isotp_handler.h:13-56](), [bus_protocols/isotp_message.h:1-18](), [bus_protocols/uds_handler.h:84-125](), [re/isotp_interpreterwindow.h:14-51]()

## Frame Types and Processing

ISO-TP defines four frame types for message transmission, each identified by the first 4 bits of the data field (Protocol Control Information):

```mermaid
graph TD
    subgraph "ISO-TP Message Types"
        SF["Single Frame (SF)"]
        FF["First Frame (FF)"]
        CF["Consecutive Frame (CF)"]
        FC["Flow Control (FC)"]
    end
    
    SF -->|"PCI=0, Messages ≤7 bytes"| Complete["Complete Message"]
    FF -->|"PCI=1, Start of multi-frame"| Multi["Multi-frame Message"]
    CF -->|"PCI=2, Subsequent frames"| Multi
    FC -->|"PCI=3, Controls transmission"| Multi
```

### Frame Format Details

1. **Single Frame (SF)**:
   - Format: `[0 | Length (4 bits)] [Data (up to 7 bytes)]`
   - Used for messages that fit in a single CAN frame
   - Processed in `processFrame()` case 0 (lines 183-220)

2. **First Frame (FF)**:
   - Format: `[1 | Length MSB (4 bits)] [Length LSB (8 bits)] [Data (up to 6 bytes)]`
   - Begins a multi-frame message transmission
   - Processed in `processFrame()` case 1 (lines 221-265)

3. **Consecutive Frame (CF)**:
   - Format: `[2 | Sequence Number (4 bits)] [Data (up to 7 bytes)]`
   - Continues a multi-frame message with sequential data
   - Processed in `processFrame()` case 2 (lines 266-294)

4. **Flow Control (FC)**:
   - Format: `[3 | Flow Status (4 bits)] [Block Size (8 bits)] [Separation Time (8 bits)]`
   - Controls the flow of consecutive frames
   - Processed in `processFrame()` case 3 (lines 295-319)

Sources: [bus_protocols/isotp_handler.cpp:153-321]()

## Message Flow

The transmission of multi-frame ISO-TP messages follows a specific sequence:

```mermaid
sequenceDiagram
    participant Sender
    participant Receiver
    
    Sender->>Receiver: First Frame (FF) with total length and initial data
    Note over Receiver: Creates message buffer entry
    Receiver->>Sender: Flow Control (FC) with BS=0, ST=3 (if flow control enabled)
    Note over Sender: Sets transmission parameters
    Sender->>Receiver: Consecutive Frame 1 (CF), SN=1
    Sender->>Receiver: Consecutive Frame 2 (CF), SN=2
    Note over Sender,Receiver: Additional frames as needed
    Sender->>Receiver: Final Consecutive Frame (CF)
    Note over Receiver: Completes message assembly
    Note over Receiver: Emits newISOMessage signal
```

### Sending Messages

When sending ISO-TP messages through `sendISOTPFrame()`:

1. For small messages (< 8 bytes):
   - Creates a Single Frame with data length in first byte
   - Sends immediately through CANConManager

2. For larger messages:
   - Sends First Frame with total length and first data segment
   - Queues Consecutive Frames with proper sequence numbers
   - Waits for Flow Control response before sending queued frames
   - Uses frameTimer to control transmission timing

Sources: [bus_protocols/isotp_handler.cpp:51-103]() (sendISOTPFrame), [bus_protocols/isotp_handler.cpp:347-374]() (frameTimerTick)

### Receiving Messages

When receiving ISO-TP messages:

1. The `rapidFrames()` method receives CAN frames from CANConManager
2. Frames matching filters are passed to `processFrame()`
3. `processFrame()` identifies frame type and processes accordingly
4. Messages are stored in the messageBuffer hash table until complete
5. Complete messages are emitted through the `newISOMessage` signal

Sources: [bus_protocols/isotp_handler.cpp:126-151]() (rapidFrames), [bus_protocols/isotp_handler.cpp:153-321]() (processFrame), [bus_protocols/isotp_handler.cpp:323-345]() (checkNeedFlush)

## Configuration Options

The ISOTP_HANDLER provides several configuration options:

| Option | Description | Method |
|--------|-------------|--------|
| Extended Addressing | Uses first byte of data field for addressing | `setExtendedAddressing(bool mode)` |
| Flow Control | Enables automatic flow control responses | `setFlowCtrl(bool state)` |
| Reception | Toggles processing of incoming frames | `setReception(bool mode)` |
| Process All | Process all CAN frames as potential ISO-TP frames | `setProcessAll(bool state)` |
| Filtering | Specify which CAN IDs to process | `addFilter()`, `removeFilter()`, `clearAllFilters()` |
| Partial Messages | Allows emitting incomplete messages | `setEmitPartials(bool mode)` |

Sources: [bus_protocols/isotp_handler.h:20-28](), [bus_protocols/isotp_handler.cpp:24-49](), [bus_protocols/isotp_handler.cpp:376-402]()

## ISO-TP Interpreter UI

SavvyCAN provides a dedicated ISO-TP Interpreter window for viewing and analyzing ISO-TP messages:

```mermaid
graph TD
    CANFrames["CAN Frames"] --> ISOTP_HANDLER["ISOTP_HANDLER\n(Decoding Engine)"]
    ISOTP_HANDLER --> ISOTP_MESSAGE["ISOTP_MESSAGE\n(Assembled Messages)"]
    ISOTP_MESSAGE --> InterpreterWindow["ISOTP_InterpreterWindow\n(User Interface)"]
    ISOTP_MESSAGE --> UDS_HANDLER["UDS_HANDLER\n(Higher Protocol)"]
    UDS_HANDLER --> UDS_MESSAGE["UDS_MESSAGE"]
    UDS_MESSAGE --> InterpreterWindow
    
    subgraph "UI Components"
        InterpreterWindow --> TableView["tableIsoFrames\n(Message List)"]
        InterpreterWindow --> DetailView["txtFrameDetails\n(Message Details)"]
        InterpreterWindow --> FilterList["listFilter\n(ID Filtering)"]
    end
```

The ISO-TP Interpreter window features:

1. **Message List**: Displays all decoded ISO-TP messages in a table format with timestamp, ID, bus, direction, length, and data.

2. **ID Filtering**: Allows selective viewing of messages by CAN ID.

3. **Message Details**: Shows payload data and UDS interpretation when a message is selected.

4. **Configuration Options**:
   - Enable/disable extended addressing
   - Show/hide incomplete messages
   - Interpret previously captured frames

5. **Data Export**: Save decoded messages to text files for further analysis.

Sources: [re/isotp_interpreterwindow.cpp:1-364](), [ui/isotp_interpreterwindow.ui:1-132]()

## Integration with UDS

ISO-TP serves as the transport layer for the Unified Diagnostic Services (UDS) protocol:

```mermaid
sequenceDiagram
    participant CAN as "CAN Bus"
    participant ISOTP as "ISOTP_HANDLER"
    participant UDS as "UDS_HANDLER"
    participant UI as "UI Components"
    
    CAN->>ISOTP: CAN frames
    ISOTP->>ISOTP: processFrame()
    ISOTP->>ISOTP: Assemble message
    ISOTP->>UDS: newISOMessage(ISOTP_MESSAGE)
    UDS->>UDS: tryISOtoUDS()
    UDS->>UDS: Parse service, subfunction
    UDS->>UI: newUDSMessage(UDS_MESSAGE)
    UI->>UI: Display and analyze
```

The UDS_HANDLER:

1. Receives complete ISO-TP messages via `gotISOTPFrame()` method
2. Converts them to UDS_MESSAGE structures using `tryISOtoUDS()`
3. Extracts service IDs and subfunctions
4. Emits UDS messages for display in the UI
5. Can send UDS requests through ISO-TP using `sendUDSFrame()`

For full details on UDS functionality, see [UDS Protocol](#7.3).

Sources: [bus_protocols/uds_handler.cpp:185-247](), [bus_protocols/uds_handler.cpp:274-293]()

## Practical Example

When working with the ISO-TP protocol in SavvyCAN:

1. To view ISO-TP messages:
   - Open the ISO-TP Interpreter window
   - Start capturing CAN frames
   - ISO-TP messages will be automatically decoded and displayed

2. To send ISO-TP messages:
   - Use the `sendISOTPFrame()` method programmatically
   - Or send UDS messages which use ISO-TP as transport

3. To filter specific ISO-TP messages:
   - Add filters through the UI or programmatically with `addFilter()`
   - Or enable "Process All" to see all potential ISO-TP traffic

Sources: [bus_protocols/isotp_handler.cpp:51-103](), [bus_protocols/isotp_handler.cpp:381-389](), [re/isotp_interpreterwindow.cpp:138-165]()

---

# Page: UDS Protocol

# UDS Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bus_protocols/isotp_handler.cpp](bus_protocols/isotp_handler.cpp)
- [bus_protocols/isotp_handler.h](bus_protocols/isotp_handler.h)
- [bus_protocols/isotp_message.h](bus_protocols/isotp_message.h)
- [bus_protocols/uds_handler.cpp](bus_protocols/uds_handler.cpp)
- [bus_protocols/uds_handler.h](bus_protocols/uds_handler.h)
- [re/isotp_interpreterwindow.cpp](re/isotp_interpreterwindow.cpp)
- [re/isotp_interpreterwindow.h](re/isotp_interpreterwindow.h)
- [re/udsscanwindow.cpp](re/udsscanwindow.cpp)
- [re/udsscanwindow.h](re/udsscanwindow.h)
- [ui/isotp_interpreterwindow.ui](ui/isotp_interpreterwindow.ui)
- [ui/udsscanwindow.ui](ui/udsscanwindow.ui)

</details>



This page details the Unified Diagnostic Services (UDS) protocol implementation in SavvyCAN. UDS is a standardized automotive diagnostic protocol (ISO 14229) used to diagnose and configure vehicle ECUs. The documentation covers how SavvyCAN handles UDS communication, the scanning interface, and supported service types.

For information about the underlying transport protocol, see [ISOTP Protocol](#7.2).

## UDS Protocol Overview

UDS operates as a higher-level protocol in the automotive diagnostic stack, running on top of the ISO-TP transport layer, which itself operates over CAN. This layered architecture enables diagnostic communication with ECUs beyond the 8-byte limitation of standard CAN frames.

### Protocol Layering

```mermaid
graph TD
    CAN["CAN Frame"]
    ISOTP["ISO-TP Message"]
    UDS["UDS Message"]
    
    CAN -->|"Segmented into/Reassembled from"| ISOTP
    ISOTP -->|"Interpreted as"| UDS
```

Sources: [bus_protocols/uds_handler.cpp:1-5](). [bus_protocols/isotp_handler.cpp:1-4]()

### Message Structure

```mermaid
classDiagram
    class CANFrame {
        +frameId()
        +payload()
        +isReceived
        +bus
    }
    
    class ISOTP_MESSAGE {
        +reportedLength
        +lastSequence
        +isMultiframe
    }
    
    class UDS_MESSAGE {
        +service
        +subFunc
        +subFuncLen
        +isErrorReply
    }
    
    CANFrame <|-- ISOTP_MESSAGE
    ISOTP_MESSAGE <|-- UDS_MESSAGE
```

A UDS message consists of:
1. **Service ID**: Single byte identifying the requested service
2. **Sub-function** (optional): Specifies particular operations within a service
3. **Data payload** (optional): Additional parameters required by the service

Responses follow two patterns:
- **Positive response**: Service ID + 0x40, followed by response data
- **Negative response**: Service ID 0x7F, followed by original service ID and error code

Sources: [bus_protocols/uds_handler.h:73-82](). [bus_protocols/isotp_message.h:1-19]()

## UDS Services

SavvyCAN supports a comprehensive set of UDS services as defined in the ISO 14229 standard:

```mermaid
graph TD
    UDS["UDS Services"]
    
    UDS --> SESS["Session Control (0x10)"]
    UDS --> RESET["ECU Reset (0x11)"]
    UDS --> DTC["Diagnostic Trouble Codes"]
    UDS --> DATA["Data Access"]
    UDS --> CTRL["Control Functions"]
    UDS --> SEC["Security Access (0x27)"]
    UDS --> UPLOAD["Upload/Download"]
    UDS --> TP["Tester Present (0x3E)"]
    
    DTC --> CDTC["Clear DTCs (0x14)"]
    DTC --> RDTC["Read DTCs (0x19)"]
    
    DATA --> RDBI["Read Data By ID (0x22)"]
    DATA --> RMBA["Read Memory By Address (0x23)"]
    DATA --> RSBI["Read Scaling By ID (0x24)"]
    DATA --> WDBI["Write Data By ID (0x2E)"]
    DATA --> WMBA["Write Memory By Address (0x3D)"]
    
    CTRL --> CC["Communication Control (0x28)"]
    CTRL --> IO["I/O Control (0x2F)"]
    CTRL --> RC["Routine Control (0x31)"]
    
    UPLOAD --> RD["Request Download (0x34)"]
    UPLOAD --> RU["Request Upload (0x35)"]
    UPLOAD --> TD["Transfer Data (0x36)"]
    UPLOAD --> RTE["Request Transfer Exit (0x37)"]
```

The following table shows key UDS services supported in SavvyCAN:

| Service ID | Name | Description |
|------------|------|-------------|
| 0x10 | Diagnostic Session Control | Controls diagnostic session type |
| 0x11 | ECU Reset | Resets the ECU |
| 0x14 | Clear Diagnostic Information | Clears DTCs and stored values |
| 0x19 | Read DTC Information | Reads diagnostic trouble codes |
| 0x22 | Read Data By Identifier | Reads data using standardized IDs |
| 0x23 | Read Memory By Address | Reads raw memory from specified address |
| 0x27 | Security Access | Authentication for secured services |
| 0x28 | Communication Control | Controls ECU communication behavior |
| 0x2E | Write Data By Identifier | Writes data using standardized IDs |
| 0x2F | Input/Output Control | Controls input/output parameters |
| 0x31 | Routine Control | Executes diagnostic routines |
| 0x3E | Tester Present | Keeps diagnostic session active |

Sources: [bus_protocols/uds_handler.h:12-63](). [bus_protocols/uds_handler.cpp:44-94]()

## UDS Implementation Architecture

SavvyCAN's UDS implementation consists of several cooperating components:

```mermaid
graph TD
    UI["UdsScanWindow"]
    UDSHANDLER["UDS_HANDLER"]
    ISOTPHANDLER["ISOTP_HANDLER"]
    CANCONMGR["CANConManager"]
    
    UI -->|"sendUDSFrame"| UDSHANDLER
    UDSHANDLER -->|"sendISOTPFrame"| ISOTPHANDLER
    ISOTPHANDLER -->|"sendFrame"| CANCONMGR
    
    CANCONMGR -->|"framesReceived"| ISOTPHANDLER
    ISOTPHANDLER -->|"newISOMessage"| UDSHANDLER
    UDSHANDLER -->|"newUDSMessage"| UI
```

Key components:
- **UDS_HANDLER**: Core class that manages UDS message processing and interpretation
- **ISOTP_HANDLER**: Handles ISO-TP transport responsibilities
- **UdsScanWindow**: User interface for performing UDS scanning operations

Sources: [bus_protocols/uds_handler.cpp:164-183](). [re/udsscanwindow.cpp:26-41]()

## UDS Scanner

The UDS Scanner is a powerful tool in SavvyCAN that enables users to probe ECUs for supported UDS services.

### Scan Types

The scanner supports multiple scan types (defined in `SCAN_TYPE` enum):

- **Tester Present**: Basic connectivity test
- **Session Control**: Tests various diagnostic sessions
- **Communication Control**: Tests communication modes
- **ECU Reset**: Tests different reset types
- **Clear/Read DTCs**: Tests DTC operations
- **Security Access**: Probes security access levels
- **Read By ID/Address/Scaling**: Tests data reading services
- **IO Control**: Tests I/O control operations
- **Routine Control**: Tests routine execution
- **Custom UDS**: User-defined custom tests

Sources: [re/udsscanwindow.h:13-28](). [re/udsscanwindow.cpp:10-24]()

### Scanner Workflow

```mermaid
graph TD
    CONFIG["Configure Scan Parameters"]
    SETUPSCAN["setupScan()"]
    STARTSCAN["startScan()"]
    SENDNEXT["sendNextMsg()"]
    TIMEOUT["timeOut()"]
    REPLY["gotUDSReply()"]
    FINISH["Scan Complete"]
    
    CONFIG --> SETUPSCAN
    SETUPSCAN --> STARTSCAN
    STARTSCAN --> SENDNEXT
    SENDNEXT --> |"wait for reply"| TIMEOUT
    SENDNEXT --> |"wait for reply"| REPLY
    TIMEOUT -->|"no reply"| SENDNEXT
    REPLY -->|"got reply"| SENDNEXT
    SENDNEXT -->|"no more messages"| FINISH
```

The scanner:
1. Configures scan parameters (ID range, bus, scan type, etc.)
2. Generates appropriate UDS messages based on scan type
3. Sends messages and waits for responses
4. Records and displays responses in a hierarchical tree view
5. Allows saving results for later analysis

Sources: [re/udsscanwindow.cpp:626-669](). [re/udsscanwindow.cpp:884-931]()

### Scanner Configuration

The scanner provides extensive configuration options:

- **ID Range**: Start and end CAN IDs to scan
- **Bus Selection**: Which CAN bus to scan
- **Reply Options**: 
  - Show/hide no-reply results
  - Adaptive reply offset
  - Fixed reply offset
- **Timeout**: Maximum wait time for responses
- **Session Type**: Session context for the scan
- **Sub-function Parameters**: For applicable scan types
- **Service Range**: For custom UDS scans

Multiple scan configurations can be created, saved, and loaded for reuse.

Sources: [re/udsscanwindow.cpp:119-190](). [ui/udsscanwindow.ui:1-510]()

## Working with UDS Messages

### Sending UDS Messages

To send a UDS message programmatically:

```cpp
UDS_MESSAGE msg;
msg.bus = 0;
msg.setFrameId(0x7E0);
msg.service = UDS_SERVICES::TESTER_PRESENT;
msg.subFuncLen = 1;
msg.subFunc = 0;

udsHandler->sendUDSFrame(msg);
```

Sources: [bus_protocols/uds_handler.cpp:274-293]()

### Receiving UDS Messages

Messages are received via the `newUDSMessage` signal:

```cpp
connect(udsHandler, &UDS_HANDLER::newUDSMessage, this, &MyClass::handleUDSMessage);

void MyClass::handleUDSMessage(UDS_MESSAGE msg) {
    if (msg.isErrorReply) {
        // Handle negative response
    } else {
        // Handle positive response
    }
}
```

Sources: [re/udsscanwindow.cpp:51-52](). [re/udsscanwindow.cpp:782-842]()

### Interpreting UDS Messages

The `UDS_HANDLER` provides helper methods for interpreting messages:

- `getServiceShortDesc/getServiceLongDesc`: Get service descriptions
- `getNegativeResponseShort/getNegativeResponseLong`: Get error descriptions
- `getDetailedMessageAnalysis`: Comprehensive message analysis

The detailed analysis function examines message contents and provides human-readable interpretation, including:
- Service information
- Sub-function details
- Parameter meanings
- Error explanations

Sources: [bus_protocols/uds_handler.cpp:294-311](). [bus_protocols/uds_handler.cpp:354-621]()

## UDS Scanner Interface

The scanner interface is organized into several sections:

1. **Scan Configuration Management**:
   - List of saved scan configurations
   - Add/Delete/Save/Load buttons

2. **Scan Parameters**:
   - ID range and bus selection
   - Timeout and reply settings
   - Scan type selection
   - Service/sub-function parameters

3. **Results Display**:
   - Hierarchical tree view showing:
     - ECU ID (level 1)
     - Response ID or "NO REPLY" (level 2)
     - Service (level 3)
     - Sub-function (level 4)
     - Response details (leaf nodes)
   - Color-coded responses (green for positive, red for negative)

4. **Scan Execution**:
   - Run all configured scans
   - Run selected scan
   - Save results to file
   - Progress tracking

Sources: [ui/udsscanwindow.ui:16-493](). [re/udsscanwindow.cpp:542-563]()

## Negative Response Handling

UDS negative responses follow a standard format with service ID 0x7F, followed by the original service ID and an error code. SavvyCAN includes comprehensive mapping of error codes to human-readable descriptions:

| Error Code | Name | Description |
|------------|------|-------------|
| 0x10 | General Reject | General rejection |
| 0x11 | Service Not Supported | ECU does not support this service |
| 0x12 | Sub-function Not Supported | ECU does not support this sub-function |
| 0x13 | Invalid Format | Invalid request format |
| 0x22 | Conditions Not Correct | Prerequisite conditions not met |
| 0x33 | Security Access Denied | Security access denied |
| 0x78 | Response Pending | Request successful but response pending |

The scanner displays these descriptions in the results tree, making it easier to understand why a request was rejected.

Sources: [bus_protocols/uds_handler.cpp:96-162](). [re/udsscanwindow.cpp:827-834]()

---

# Page: Scripting System

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scriptcontainer.cpp](scriptcontainer.cpp)
- [scriptcontainer.h](scriptcontainer.h)
- [scriptingwindow.cpp](scriptingwindow.cpp)
- [scriptingwindow.h](scriptingwindow.h)
- [ui/scriptingwindow.ui](ui/scriptingwindow.ui)

</details>



## Purpose and Scope

The SavvyCAN Scripting System provides an embedded JavaScript environment for automating interactions with CAN bus data. It allows users to create custom scripts that can send and receive CAN frames, process ISO-TP and UDS messages, and perform automated testing, data analysis, or vehicle communication tasks. This document covers the architecture of the scripting system, the scripting window interface, and the JavaScript API available to script developers.

Sources: [scriptcontainer.h:1-118](), [scriptingwindow.h:1-67]()

## Architecture Overview

The Scripting System consists of a JavaScript engine (QJSEngine) and various helper classes that expose CAN, ISO-TP, and UDS functionality to scripts. 

```mermaid
classDiagram
    ScriptingWindow --> ScriptContainer : creates/manages
    ScriptContainer --> QJSEngine : contains
    ScriptContainer --> CANScriptHelper : creates
    ScriptContainer --> ISOTPScriptHelper : creates
    ScriptContainer --> UDSScriptHelper : creates
    CANScriptHelper --> CANConManager : sends/receives frames
    ISOTPScriptHelper --> ISOTP_HANDLER : processes messages
    UDSScriptHelper --> UDS_HANDLER : processes messages
    
    class ScriptingWindow {
      -scripts: List~ScriptContainer~
      -currentScript: ScriptContainer
      +loadNewScript()
      +createNewScript()
      +recompileScript()
    }
    
    class ScriptContainer {
      -scriptEngine: QJSEngine
      -compiledScript: QJSValue
      -canHelper: CANScriptHelper
      -isoHelper: ISOTPScriptHelper
      -udsHelper: UDSScriptHelper
      +compileScript()
      +setTickInterval()
    }
    
    class CANScriptHelper {
      -gotFrameFunction: QJSValue
      +setFilter()
      +sendFrame()
    }
    
    class ISOTPScriptHelper {
      -handler: ISOTP_HANDLER
      +setFilter()
      +sendISOTP()
    }
    
    class UDSScriptHelper {
      -handler: UDS_HANDLER
      +setFilter()
      +sendUDS()
    }
```

**Diagram: Scripting System Class Architecture**

Sources: [scriptcontainer.cpp:7-45](), [scriptcontainer.h:74-116](), [scriptingwindow.cpp:14-63]()

## Script Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant SW as "ScriptingWindow"
    participant SC as "ScriptContainer"
    participant Engine as "QJSEngine"
    participant Helper as "Helper Classes"
    participant CANBus as "CAN Bus"
    
    User->>SW: Edit script
    User->>SW: Click "Recompile"
    SW->>SC: compileScript()
    SC->>Engine: evaluate(scriptText)
    SC->>SC: Register callbacks
    
    Note over SC,Engine: Setup Phase
    SC->>Engine: Call setup() function
    
    Note over SC,Engine: Execution Phase
    loop Timer interval
        SC->>Engine: Call tick() function
        Engine->>Helper: Maybe call sendFrame/sendISOTP/sendUDS
        Helper->>CANBus: Send data
    end
    
    CANBus->>Helper: Receive data
    Helper->>Engine: Call callback (gotCANFrame/etc)
```

**Diagram: Script Execution Flow**

Sources: [scriptcontainer.cpp:47-101](), [scriptcontainer.cpp:127-139]()

## Scripting Window Interface

The Scripting Window provides a graphical interface for creating, loading, editing, and managing scripts.

The interface consists of several key areas:
- Script List: Shows currently loaded scripts
- Script Editor: Allows viewing and editing script code
- Public Variables: Shows script variables that can be monitored or modified
- Log Window: Displays output from scripts

```mermaid
graph TD
    subgraph "Scripting Window UI"
        ScriptList["Script List"]
        ScriptManagement["Script Management Buttons<br>(New/Load/Delete)"]
        ScriptEditor["Script Editor"]
        EditorActions["Editor Actions<br>(Save/Revert/Recompile)"]
        VariablesTable["Public Variables Table"]
        LogWindow["Log Window"]
        LogActions["Log Actions<br>(Clear/Save)"]
    end
    
    ScriptList --> ScriptManagement
    ScriptEditor --> EditorActions
    LogWindow --> LogActions
```

**Diagram: Scripting Window Layout**

Sources: [ui/scriptingwindow.ui:1-212](), [scriptingwindow.cpp:14-43]()

## Script Container

The `ScriptContainer` class encapsulates a single JavaScript script, handling its compilation, execution, and providing access to CAN bus functionality.

Key responsibilities:
- Compiles and executes JavaScript code
- Provides helper objects to scripts (`host`, `can`, `isotp`, `uds`)
- Manages script callbacks and periodic execution
- Facilitates communication between the script and SavvyCAN

```mermaid
stateDiagram-v2
    [*] --> Created: New script created
    Created --> Compiled: compileScript()
    Compiled --> Running: setup() called
    Running --> Running: tick() called periodically
    Running --> Idle: timer stopped
    Idle --> Running: timer started
    Running --> [*]: script deleted
    Idle --> [*]: script deleted
    Compiled --> [*]: script deleted
```

**Diagram: Script Container Lifecycle**

Sources: [scriptcontainer.cpp:7-45](), [scriptcontainer.cpp:47-101](), [scriptcontainer.cpp:127-139]()

## JavaScript API

Scripts have access to several objects that provide functionality for interacting with CAN bus data:

| Object | Purpose | Key Methods |
|--------|---------|-------------|
| `host` | Interface to the script container | `log()`, `setTickInterval()`, `addParameter()` |
| `can` | Sending/receiving raw CAN frames | `setFilter()`, `sendFrame()` |
| `isotp` | ISO-TP protocol support | `setFilter()`, `sendISOTP()` |
| `uds` | UDS protocol support | `setFilter()`, `sendUDS()` |

Sources: [scriptcontainer.cpp:70-80](), [scriptcontainer.h:17-72]()

### Host Interface

The `host` object provides methods for interacting with the script container:

| Method | Parameters | Description |
|--------|------------|-------------|
| `log` | `message` | Logs a message to the script log window |
| `setTickInterval` | `interval` | Sets the interval in milliseconds for the `tick()` function |
| `addParameter` | `name` | Registers a variable to be shown in the Variables table |

Sources: [scriptcontainer.cpp:109-144]()

### CAN Interface

The `can` object provides methods for working with raw CAN frames:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving CAN frames |
| `clearFilters` | None | Clears all CAN filters |
| `sendFrame` | `bus, id, length, data` | Sends a CAN frame |

CAN callback function prototype:
```javascript
function gotCANFrame(bus, id, length, data) {
    // bus: bus number the frame came from
    // id: CAN ID of the frame
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:195-275]()

### ISO-TP Interface

The `isotp` object provides methods for working with ISO-TP protocol messages:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving ISO-TP messages |
| `clearFilters` | None | Clears all ISO-TP filters |
| `sendISOTP` | `bus, id, length, data` | Sends an ISO-TP message |

ISO-TP callback function prototype:
```javascript
function gotISOTPMessage(bus, id, length, data) {
    // bus: bus number the message came from
    // id: CAN ID of the message
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:281-350]()

### UDS Interface

The `uds` object provides methods for working with UDS protocol messages:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving UDS messages |
| `clearFilters` | None | Clears all UDS filters |
| `sendUDS` | `bus, id, service, sublen, subFunc, length, data` | Sends a UDS message |

UDS callback function prototype:
```javascript
function gotUDSMessage(bus, id, service, subFunc, length, data) {
    // bus: bus number the message came from
    // id: CAN ID of the message
    // service: UDS service ID
    // subFunc: UDS sub-function
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:355-429]()

## Script Lifecycle Functions

Scripts can implement the following functions that will be called at specific times:

| Function | Description |
|----------|-------------|
| `setup()` | Called once when the script is compiled |
| `tick()` | Called periodically based on the interval set by `host.setTickInterval()` |
| `gotCANFrame()` | Called when a CAN frame matching a filter is received |
| `gotISOTPMessage()` | Called when an ISO-TP message matching a filter is received |
| `gotUDSMessage()` | Called when a UDS message matching a filter is received |

Sources: [scriptcontainer.cpp:82-98](), [scriptcontainer.cpp:127-139]()

## Script Variables and Parameters

Scripts can expose variables to the SavvyCAN UI by using `host.addParameter()`. These variables will be displayed in the Variables table and can be monitored and modified from the UI.

```javascript
// Example of exposing variables
var counter = 0;
host.addParameter("counter");  // This will show up in the Variables table
```

When a variable is modified in the UI, its value in the script is updated automatically.

Sources: [scriptcontainer.cpp:141-188](), [scriptingwindow.cpp:87-102]()

## Script Management

The Scripting Window provides several functions for managing scripts:

| Function | Description |
|----------|-------------|
| New | Creates a new empty script |
| Load | Loads a script from a file |
| Delete | Removes the selected script |
| Save | Saves the current script |
| Save As | Saves the current script to a new file |
| Revert | Reverts changes to the last compiled version |
| Reload | Reloads the script from disk |
| Recompile | Compiles the current script |

Sources: [scriptingwindow.cpp:190-418]()

## Example Script

Here's a simple example script that demonstrates basic functionality:

```javascript
// This function is called once when the script is loaded
function setup() {
    host.log("Script started");
    
    // Set a filter to receive frames with ID 0x100 on bus 0
    can.setFilter(0x100, 0xFFF, 0);
    
    // Set tick interval to 1000ms (1 second)
    host.setTickInterval(1000);
    
    // Expose counter variable to UI
    counter = 0;
    host.addParameter("counter");
}

// This function is called periodically based on the tick interval
function tick() {
    // Increment counter
    counter++;
    
    // Send a CAN frame with ID 0x200 on bus 0
    var data = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08];
    can.sendFrame(0, 0x200, 8, data);
    
    host.log("Tick: " + counter);
}

// This function is called when a frame matching our filter is received
function gotCANFrame(bus, id, length, data) {
    host.log("Received frame - ID: 0x" + id.toString(16) + 
             ", Length: " + length + 
             ", Data: " + dataToHexString(data));
}

// Helper function to convert data array to hex string
function dataToHexString(data) {
    var str = "";
    for (var i = 0; i < data.length; i++) {
        str += data[i].toString(16).padStart(2, '0') + " ";
    }
    return str;
}
```

---

# Page: Build & Deployment

# Build & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.travis.yml](.travis.yml)
- [SavvyCAN.desktop](SavvyCAN.desktop)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)
- [icons/SavvyIcon.png](icons/SavvyIcon.png)
- [icons/hicolor/256x256/apps/SavvyCAN.png](icons/hicolor/256x256/apps/SavvyCAN.png)
- [icons/hicolor/scalable/apps/SavvyCAN.png](icons/hicolor/scalable/apps/SavvyCAN.png)
- [install.sh](install.sh)
- [qt-installer-windows.qs](qt-installer-windows.qs)

</details>



This document covers the build and deployment processes for SavvyCAN, explaining how the application is compiled, packaged, and released for different platforms (Linux, macOS, and Windows). It details the continuous integration (CI) systems, platform-specific build requirements, and release mechanisms.

## Continuous Integration Systems

SavvyCAN uses automated build pipelines to produce platform-specific packages when code changes are pushed to the repository.

```mermaid
flowchart TD
    subgraph "CI Trigger"
        Push["Push to master"] --> TriggerCI
        Tag["Tagged commit"] --> TriggerCI
        TriggerCI["Trigger CI builds"]
    end
    
    subgraph "Build Jobs"
        Linux["Linux build (AppImage)"]
        MacX64["macOS x64 build (DMG)"]
        MacARM["macOS ARM64 build (DMG)"]
        Win["Windows build (ZIP)"]
        
        TriggerCI --> Linux
        TriggerCI --> MacX64
        TriggerCI --> MacARM
        TriggerCI --> Win
    end
    
    subgraph "Artifacts"
        Linux --> LinuxArtifact["SavvyCAN-Linux_x64.AppImage"]
        MacX64 --> MacX64Artifact["SavvyCAN_x64.dmg"]
        MacARM --> MacARMArtifact["SavvyCAN_arm64.dmg"]
        Win --> WinArtifact["SavvyCAN-Windows_x64.zip"]
    end
    
    subgraph "Deployment"
        LinuxArtifact --> Upload["Upload artifacts"]
        MacX64Artifact --> Upload
        MacARMArtifact --> Upload
        WinArtifact --> Upload
        
        Upload --> IsTag{"Is tagged commit?"}
        IsTag -->|Yes| Release["Create GitHub Release"]
        IsTag -->|No| PreRelease["Update continuous pre-release"]
        
        PreRelease --> Notify["Notify Discord"]
        Release --> Notify
    end
```

Sources: [.github/workflows/build.yml](), [.travis.yml]()

### GitHub Actions

The primary build system is GitHub Actions, defined in `.github/workflows/build.yml`. This workflow builds for all supported platforms and is triggered on pushes to the master branch.

```mermaid
classDiagram
    class BuildWorkflow {
        name: Build
        on: push to master
        jobs:
            - buildlinux
            - buildmacos86
            - buildmacos-arm64
            - buildwindows
            - pre-release
            - notify
    }
    
    class LinuxBuild {
        runs-on: ubuntu-22.04
        steps:
            - Prepare Environment
            - Install Qt
            - Clone repository
            - Compile (qmake & make)
            - Package (AppImage)
            - Upload artifact
    }
    
    class MacOSX64Build {
        runs-on: macos-13
        steps:
            - Install Qt via brew
            - Clone repository
            - Compile (qmake & make)
            - Package (DMG)
            - Upload artifact
    }
    
    class MacOSARMBuild {
        runs-on: macos-14
        steps:
            - Install Qt via brew
            - Clone repository
            - Compile (qmake & make)
            - Package (DMG)
            - Upload artifact
    }
    
    class WindowsBuild {
        runs-on: windows-2019
        steps:
            - Install Qt
            - Clone repository
            - Set up MSVC
            - Compile (qmake & nmake)
            - Package (copy DLLs & zip)
            - Upload artifact
    }
    
    class PreRelease {
        runs-on: ubuntu-latest
        needs: [all build jobs]
        steps:
            - Download artifacts
            - Create/update pre-release
    }
    
    class DiscordNotify {
        runs-on: ubuntu-latest
        needs: [all build jobs]
        steps:
            - Format commit message
            - Send Discord webhook
    }
    
    BuildWorkflow --> LinuxBuild
    BuildWorkflow --> MacOSX64Build
    BuildWorkflow --> MacOSARMBuild
    BuildWorkflow --> WindowsBuild
    BuildWorkflow --> PreRelease
    BuildWorkflow --> DiscordNotify
```

Sources: [.github/workflows/build.yml:7-201]()

### Travis CI

There is also a Travis CI configuration in `.travis.yml` which appears to be a secondary/legacy system. It primarily handles Linux builds, with macOS support commented out. Travis CI creates releases only on tagged commits.

Sources: [.travis.yml:1-71]()

## Build Process by Platform

### Linux Build

The Linux build process produces an AppImage, which is a self-contained package format that works on most Linux distributions without requiring installation.

Key steps:
1. Install dependencies including `libxcb` components and `libfuse2`
2. Install Qt libraries using the `jurplel/install-qt-action`
3. Clone the repository
4. Compile with `qmake CONFIG+=release PREFIX=/usr` and `make`
5. Create AppImage using `linuxdeployqt`

Command for creating the AppImage:
```
./linuxdeployqt-continuous-x86_64.AppImage appdir/usr/share/applications/SavvyCAN.desktop -appimage -extra-plugins=iconengines,platformthemes/libqgtk3.so,canbus
```

Sources: [.github/workflows/build.yml:8-38](), [.travis.yml:8-34](), [SavvyCAN.desktop]()

### macOS Build

SavvyCAN builds for both Intel (x64) and Apple Silicon (ARM64) architectures on macOS.

Key steps:
1. Install Qt5 using Homebrew
2. Compile with `qmake CONFIG+=release CONFIG+=sdk_no_version_check` and `make`
3. Copy help documentation to the app bundle
4. Create DMG using `macdeployqt`

Sources: [.github/workflows/build.yml:40-98](), [.travis.yml:46-66]()

### Windows Build

The Windows build creates a ZIP archive containing the executable and all required DLLs.

Key steps:
1. Install Qt using `jurplel/install-qt-action`
2. Set up MSVC environment variables using `vcvars64.bat`
3. Compile with `qmake CONFIG+=release` and `nmake`
4. Copy required files to package directory:
   - SavvyCAN.exe
   - Help documentation and example files
   - Qt DLLs (Core, Gui, Network, PrintSupport, Qml, SerialBus, SerialPort, Widgets)
   - Qt plugins (imageformats, platforms, styles, canbus)

Sources: [.github/workflows/build.yml:100-149](), [qt-installer-windows.qs]()

## Deployment Workflow

### Pre-release Builds

When commits are pushed to the master branch, GitHub Actions:
1. Builds for all platforms
2. Creates or updates a pre-release tagged as "continuous"
3. Attaches the latest artifacts:
   - SavvyCAN-Linux_x64.AppImage
   - SavvyCAN-Windows_x64_CIBuild.zip
   - SavvyCAN_x64.dmg (macOS Intel)
   - SavvyCAN_arm64.dmg (macOS Apple Silicon)

Sources: [.github/workflows/build.yml:151-173]()

### Tagged Releases

For tagged commits:
1. Travis CI creates a GitHub release with the Linux AppImage
2. GitHub Actions also creates a release with builds for all platforms

Sources: [.travis.yml:36-44]()

### Discord Notifications

After successful builds, a notification is sent to Discord with:
- Repository name
- Commit message
- Commit SHA
- Link to build artifacts

Sources: [.github/workflows/build.yml:175-200]()

## Manual Installation (Linux)

For Linux, there's a simple installation script (`install.sh`) that:
1. Creates desktop entries in the application menu
2. Adds a desktop shortcut

Sources: [install.sh]()

## Dependencies and Requirements

### Qt Framework Requirements

The primary external dependency is the Qt framework. SavvyCAN requires:
- Qt5 Core
- Qt5 GUI
- Qt5 Network
- Qt5 PrintSupport
- Qt5 Qml
- Qt5 SerialBus - for CAN bus connectivity
- Qt5 SerialPort - for serial device connections
- Qt5 Widgets

Sources: [.github/workflows/build.yml:129-136](), [serialbusconnection.cpp:1-9](), [lawicel_serial.cpp:1-9](), [mqtt_bus.cpp:1-9]()

### Qt Plugins Required

Qt plugins used:
- imageformats - for handling different image formats
- platforms - for OS-specific platform integration
- styles - for UI styling
- canbus - for CAN bus device support

```mermaid
graph TD
    subgraph "SavvyCAN Application"
        App["SavvyCAN Executable"]
    end
    
    subgraph "Required Qt Libraries"
        QtCore["Qt5Core.dll"]
        QtGui["Qt5Gui.dll"]
        QtNetwork["Qt5Network.dll"]
        QtPrint["Qt5PrintSupport.dll"]
        QtQml["Qt5Qml.dll"]
        QtSerialBus["Qt5SerialBus.dll"]
        QtSerialPort["Qt5SerialPort.dll"]
        QtWidgets["Qt5Widgets.dll"]
    end
    
    subgraph "Required Qt Plugins"
        ImageFormats["imageformats/*"]
        Platforms["platforms/*"]
        Styles["styles/*"]
        CANBus["canbus/*"]
    end
    
    App --> QtCore
    App --> QtGui
    App --> QtNetwork
    App --> QtPrint
    App --> QtQml
    App --> QtSerialBus
    App --> QtSerialPort
    App --> QtWidgets
    
    App --> ImageFormats
    App --> Platforms
    App --> Styles
    App --> CANBus
    
    QtSerialBus --> CANBus
    
    subgraph "Hardware Connections"
        CANBus --> SerialBusConnection["SerialBusConnection class"]
        QtSerialPort --> LAWICELSerial["LAWICELSerial class"]
        QtNetwork --> MQTT_BUS["MQTT_BUS class"]
        QtNetwork --> CANServer["CANserver class"]
    end
```

Sources: [.github/workflows/build.yml:137-144](), [serialbusconnection.h:1-24](), [lawicel_serial.h:1-31](), [canserver.cpp:1-16]()

## Cross-Platform Considerations

### Platform-Specific Connection Classes

SavvyCAN's hardware connection classes have different dependencies based on the platform:

1. `SerialBusConnection` - Uses `QCanBus` for platform-native CAN support
2. `LAWICELSerial` - Uses `QSerialPort` for serial adapters
3. `MQTT_BUS` - Uses Qt Network for MQTT connectivity
4. `CANServer` - Uses Qt Network for UDP communications

Different platforms may have varying support for these connection types, particularly for native CAN bus support via `SerialBusConnection`.

Sources: [serialbusconnection.cpp:13-44](), [lawicel_serial.cpp:12-22](), [mqtt_bus.cpp:11-27](), [canserver.cpp:18-22]()

---

# Page: GitHub Actions

# GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)

</details>



## Purpose and Scope

This document describes the GitHub Actions CI/CD (Continuous Integration/Continuous Deployment) pipeline for SavvyCAN. It explains how SavvyCAN is automatically built for multiple platforms (Linux, macOS, and Windows) and deployed as development builds upon code changes. This page focuses specifically on the GitHub Actions implementation and not on the general build requirements or manual build processes.

For information about Travis CI, which was previously used for builds, see [Travis CI](#9.2).

## Overview

SavvyCAN uses GitHub Actions to automate the build and release process across multiple platforms. The CI/CD pipeline is triggered whenever code is pushed to the master branch, ensuring that development builds are always available with the latest changes.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        Push["Push to Master Branch"] --> BuildJobs
        subgraph BuildJobs["Build Jobs (Parallel)"]
            LinuxBuild["Linux x64 Build"]
            MacOSx64Build["macOS x64 Build"]
            MacOSARM64Build["macOS ARM64 Build"]
            WindowsBuild["Windows x64 Build"]
        end
        BuildJobs --> PreRelease["Create Pre-release"]
        BuildJobs --> Notify["Discord Notification"]
    end
    PreRelease --> Artifacts["Development Build Artifacts"]
```

Sources: [.github/workflows/build.yml:3-201]()

## Workflow Configuration

The GitHub Actions workflow is defined in the `.github/workflows/build.yml` file, which specifies the trigger conditions, jobs, and steps for the build process.

### Trigger

The workflow is triggered automatically when:
- Code is pushed to the `master` branch

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Triggered: "Push to Master Branch"
    Triggered --> Building: "Start Build Jobs"
    Building --> Publishing: "Builds Complete"
    Publishing --> Notifying: "Create Pre-release"
    Notifying --> Idle: "Send Discord Message"
```

Sources: [.github/workflows/build.yml:3-7]()

## Build Jobs

The build process consists of four parallel jobs, each targeting a different platform:

### Linux x64 Build

This job builds SavvyCAN for Linux x64 platforms and packages it as an AppImage:

1. Prepares the environment by installing required dependencies
2. Installs Qt libraries using the `jurplel/install-qt-action`
3. Clones the repository
4. Compiles the project using `qmake` and `make`
5. Packages using `linuxdeployqt` to create an AppImage
6. Uploads the AppImage as an artifact

Sources: [.github/workflows/build.yml:8-38]()

### macOS x64 Build

This job builds SavvyCAN for Intel-based Macs:

1. Installs Qt5 using Homebrew
2. Clones the repository
3. Compiles the project using `qmake` and `make`
4. Packages the application into a DMG file using `macdeployqt`
5. Uploads the DMG as an artifact

Sources: [.github/workflows/build.yml:40-68]()

### macOS ARM64 Build

This job builds SavvyCAN for Apple Silicon Macs following a similar process to the macOS x64 build:

1. Installs Qt5 using Homebrew
2. Clones the repository
3. Compiles the project using `qmake` and `make`
4. Packages the application into a DMG file using `macdeployqt`
5. Uploads the DMG as an artifact

Sources: [.github/workflows/build.yml:70-98]()

### Windows x64 Build

This job builds SavvyCAN for Windows x64 platforms:

1. Installs Qt libraries using the `jurplel/install-qt-action`
2. Clones the repository
3. Compiles the project using Visual Studio tools, `qmake`, and `nmake`
4. Creates a package containing the executable, DLLs, and required resources
5. Uploads the package as an artifact

Sources: [.github/workflows/build.yml:100-149]()

## Cross-Platform Build Architecture

The build system handles multiple platforms by using platform-specific build tools and packaging processes:

```mermaid
graph TD
    Source["SavvyCAN Source Code"]
    subgraph "Build Tools"
        QtCore["Qt Framework"]
        Make["make/nmake"]
        Compilers["Platform Compilers"]
    end
    subgraph "Package Tools"
        LinuxDeploy["linuxdeployqt"]
        MacDeploy["macdeployqt"]
        WinPackage["Manual Packaging"]
    end
    subgraph "Artifacts"
        AppImage["Linux AppImage"]
        MacOSDMG["macOS DMG Files"]
        WindowsZIP["Windows ZIP"]
    end
    
    Source --> QtCore
    QtCore --> Compilers
    Compilers --> Make
    Make --> LinuxDeploy
    Make --> MacDeploy
    Make --> WinPackage
    LinuxDeploy --> AppImage
    MacDeploy --> MacOSDMG
    WinPackage --> WindowsZIP
```

Sources: [.github/workflows/build.yml:8-149]()

## Pre-release Process

A pre-release job runs after all build jobs have completed:

1. Downloads all build artifacts from the previous jobs
2. Creates a ZIP file for the Windows build
3. Creates a GitHub pre-release tagged as "continuous" with the label "Development Build"
4. Attaches all build artifacts to the release

This ensures that the latest development builds are always available for testing.

Sources: [.github/workflows/build.yml:151-174]()

## Notification System

The workflow includes a notification job that runs after all builds are complete:

1. Formats the commit message for Discord
2. Sends a webhook request to a Discord channel with:
   - Build status information
   - Commit message
   - Commit hash
   - Link to the build artifacts

This provides immediate feedback to developers about the success or failure of builds.

Sources: [.github/workflows/build.yml:175-200]()

## Integration with SavvyCAN Architecture

GitHub Actions builds the entire SavvyCAN application, which includes all components of the system. Here's how the build system relates to the application components:

```mermaid
graph TD
    subgraph "GitHub Actions"
        Workflow["Build Workflow"]
        BuildJobs["Platform-specific Builds"]
        Release["Pre-release Creation"]
    end
    
    subgraph "SavvyCAN Components"
        UI["User Interface Layer"]
        Core["Core Data Layer"]
        Hardware["Hardware Interface Layer"]
    end
    
    Workflow --> BuildJobs
    BuildJobs --> Release
    
    BuildJobs --> UI
    BuildJobs --> Core
    BuildJobs --> Hardware
    
    Core --> SerialBus["SerialBus Connection"]
    Core --> GVRET["GVRET Serial"]
    Core --> LAWICEL["LAWICEL Serial"]
    Core --> SocketCAN["SocketCAN"]
    Core --> MQTT["MQTT Connection"]
    Core --> CANServer["CAN Server"]
```

Sources: [connections/serialbusconnection.cpp:1-266](), [connections/lawicel_serial.cpp:1-710](), [connections/mqtt_bus.cpp:1-358](), [connections/canserver.cpp:1-239]()

## Platform-specific Considerations

The GitHub Actions workflow handles several platform-specific requirements:

### Linux

- Installs required XCB libraries and FUSE2 for AppImage creation
- Uses `linuxdeployqt` to bundle Qt dependencies into the AppImage
- Includes the CAN bus plugins for hardware connectivity

### macOS

- Builds for both Intel (x64) and Apple Silicon (ARM64) processors
- Uses different macOS GitHub runner versions for each architecture
- Uses `macdeployqt` to create a standalone DMG file with all dependencies

### Windows

- Uses Visual Studio 2019 to compile the application
- Manually copies required Qt DLLs and plugins
- Creates a directory structure that can be packaged into a ZIP file

## Conclusion

The GitHub Actions CI/CD pipeline provides automated builds for SavvyCAN across all supported platforms. This ensures that:

1. Development builds are always available for testing
2. Cross-platform compatibility is continuously verified
3. Developers receive immediate feedback about build issues
4. The release process is standardized and reproducible

This system plays a critical role in SavvyCAN's development workflow by ensuring that the latest code is always available in ready-to-use form for all platforms.

---

# Page: Travis CI

# Travis CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [SavvyCAN.desktop](SavvyCAN.desktop)
- [icons/SavvyIcon.png](icons/SavvyIcon.png)
- [icons/hicolor/256x256/apps/SavvyCAN.png](icons/hicolor/256x256/apps/SavvyCAN.png)
- [icons/hicolor/scalable/apps/SavvyCAN.png](icons/hicolor/scalable/apps/SavvyCAN.png)
- [install.sh](install.sh)
- [qt-installer-windows.qs](qt-installer-windows.qs)

</details>



This document details the Travis CI configuration and processes used for automated building and deployment of SavvyCAN. Travis CI provides continuous integration services that automatically build the application when code changes are pushed to the repository, ensuring code quality and generating release artifacts for distribution.

For information about GitHub Actions workflows, see [GitHub Actions](#9.1).

## Overview of Travis CI in SavvyCAN

Travis CI is configured to perform two primary functions in the SavvyCAN project:

1. Continuous integration builds for commits to `master` and `WIP` branches
2. Release builds for tagged commits

The builds are currently configured for Linux platforms, with macOS support commented out but included in the configuration for potential future use.

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PR["Pull Request/Commit to master/WIP"]
        TagCommit["Tagged Commit (Release)"]
    end

    subgraph "Travis CI"
        Build["Build Process"]
        Test["Testing"]
        Package["Package as AppImage"]
    end

    subgraph "Artifacts"
        Continuous["Continuous Build"]
        Release["GitHub Release"]
    end

    PR --> Build
    TagCommit --> Build
    Build --> Test
    Test --> Package
    Package --> Continuous
    Package --> Release

    TagCommit -..-> Release
    PR -..-> Continuous
```

Sources: [.travis.yml:3-5]()

## CI/CD Workflow

The Travis CI workflow in SavvyCAN follows a standard CI/CD pattern but with specific configurations for the project's needs:

```mermaid
flowchart LR
    subgraph "Source"
        dev["Developer Workstation"]
        github["GitHub Repository"]
    end

    subgraph "Travis CI Platform"
        trigger["Build Trigger"]
        env["Environment Setup"]
        build["Build SavvyCAN"]
        appimage["Create AppImage"]
        deploy["Deploy Artifacts"]
    end

    subgraph "Destinations"
        continuous["Continuous Builds Tag"]
        releases["GitHub Releases"]
    end

    dev -->|"Push Code"| github
    github -->|"Webhook"| trigger
    trigger -->|"Start Job"| env
    env -->|"Install Qt & Dependencies"| build
    build -->|"Successful Build"| appimage
    appimage -->|"Untagged Commit"| deploy
    appimage -->|"Tagged Commit"| deploy
    deploy -->|"master/WIP Commit"| continuous
    deploy -->|"Tagged Commit"| releases
```

Sources: [.travis.yml:7-44]()

## Travis CI Configuration

The Travis CI configuration is defined in the `.travis.yml` file at the root of the repository. The file specifies:

- The programming language (C++)
- The build matrix (currently Linux, with macOS commented out)
- Dependencies and environment setup
- Build steps
- Deployment configuration

### Build Matrix

Travis CI uses a build matrix to define different environments for building the application:

```
language: cpp

matrix:
   include:
      - os: linux
        dist: xenial
        compiler: gcc
        sudo: require
        ...
```

Sources: [.travis.yml:1-12]()

### Environment Setup

For Linux builds, the configuration installs Qt 5.14.1 and necessary dependencies:

```
before_install:
   - sudo add-apt-repository ppa:beineri/opt-qt-5.14.1-xenial -y
   - sudo apt-get update -qq

install:
   - sudo apt-get -y install qt514base qt514connectivity qt514imageformats qt514serialport qt514serialbus qt514doc qt514tools libgl1-mesa-dev
   - source /opt/qt*/bin/qt*-env.sh
```

Sources: [.travis.yml:13-19]()

### Build Process

The build process uses qmake and make to compile SavvyCAN:

```
script:
   - qmake CONFIG+=release PREFIX=/usr
   - make -j$(nproc)
   - make INSTALL_ROOT=appdir -j$(nproc) install ; find appdir/
```

Sources: [.travis.yml:21-24]()

### AppImage Creation

After a successful build, an AppImage is created using linuxdeployqt:

```
- wget -c -nv "https://github.com/probonopd/linuxdeployqt/releases/download/continuous/linuxdeployqt-continuous-x86_64.AppImage"
- chmod a+x linuxdeployqt-continuous-x86_64.AppImage
- ./linuxdeployqt-continuous-x86_64.AppImage appdir/usr/local/share/applications/SavvyCAN.desktop -appimage -extra-plugins=iconengines,platformthemes/libqgtk3.so,canbus
```

Sources: [.travis.yml:25-28]()

## AppImage Format

SavvyCAN uses the AppImage format for Linux deployments. AppImage is a format for distributing portable software on Linux without requiring installation or root privileges.

```mermaid
flowchart LR
    subgraph "AppImage Creation"
        build["SavvyCAN Build"]
        appdir["Application Directory Structure"]
        desktop["SavvyCAN.desktop File"]
        linuxdeployqt["linuxdeployqt Tool"]
        appimage["SavvyCAN AppImage"]
    end

    build -->|"install"| appdir
    desktop -->|"entry point"| linuxdeployqt
    appdir -->|"package contents"| linuxdeployqt
    linuxdeployqt -->|"compress/bundle"| appimage
```

Sources: [.travis.yml:25-28](), [SavvyCAN.desktop:1-11]()

The `SavvyCAN.desktop` file provides metadata about the application, including:

- Application name
- Generic name (CANBus reverse engineering tool)
- Icon information
- Categories for application menus
- MIME type information

## Deployment Configuration

Travis CI is configured to deploy builds in two ways:

1. **Continuous builds**: For non-tagged commits to master or WIP branches, the AppImage is uploaded using uploadtool
2. **Release builds**: For tagged commits, the AppImage is uploaded to GitHub Releases

### Continuous Builds Deployment

```
after_success:
   - wget -c https://github.com/probonopd/uploadtool/raw/master/upload.sh
   - bash upload.sh SavvyCAN*.AppImage*
```

Sources: [.travis.yml:33-34]()

### Release Builds Deployment

```
deploy:
   provider: releases
   skip_cleanup: true
   api_key: $GITHUB_TOKEN
   file_glob: true
   file: SavvyCAN*.AppImage
   on:              
      tags: true #deploy is only done on tagged builds
   draft: false
```

Sources: [.travis.yml:36-44]()

## MacOS Build Configuration (Commented Out)

The `.travis.yml` file includes a commented-out section for macOS builds. This configuration would:

1. Install Qt 5 using Homebrew
2. Build using qmake and Xcode
3. Create a DMG package
4. Upload to GitHub Releases for tagged builds

Although this configuration is not currently active, it provides a template for enabling macOS builds in the future.

Sources: [.travis.yml:46-66]()

## Branch Configuration

The Travis CI configuration includes a section that prevents builds from being triggered for certain branches:

```
branches:
  except:
    - # Do not build tags that we create when we upload to GitHub Releases
    - /^(?i:continuous)/
```

This prevents builds from being triggered when tags are created as part of the deployment process, which would create an infinite loop.

Sources: [.travis.yml:68-71]()

## Relationship to Build System

```mermaid
flowchart TD
    subgraph "SavvyCAN Repository"
        source["Source Code"]
        build_system["Build System (qmake)"]
        desktop["SavvyCAN.desktop"]
        travis["Travis CI Configuration"]
    end

    subgraph "External Systems"
        github["GitHub"]
        travis_ci["Travis CI Service"]
        github_releases["GitHub Releases"]
    end

    source -->|"describes build"| build_system
    build_system -->|"used by"| travis
    desktop -->|"used by"| travis
    travis -->|"configures"| travis_ci
    github -->|"triggers"| travis_ci
    travis_ci -->|"builds"| source
    travis_ci -->|"deploys to"| github_releases
```

Sources: [.travis.yml:1-71]()

## Troubleshooting Travis CI Builds

When Travis CI builds fail, there are several common issues to check:

1. **Dependencies issues**: Ensure all required dependencies are properly specified in the `.travis.yml` file
2. **Build errors**: Check the build log for compilation errors
3. **Deployment failures**: Verify that the `GITHUB_TOKEN` environment variable is correctly set and has appropriate permissions

For continuous builds, the AppImage is uploaded to a temporary location and the URL is provided in the build log. For release builds, the AppImage is attached to the GitHub release.

## Summary

Travis CI provides automated building and deployment for SavvyCAN, ensuring that:

1. Code is continuously built and tested
2. Release artifacts (AppImages) are automatically generated
3. Releases are published to GitHub Releases

This automation helps maintain code quality and simplifies the release process, allowing developers to focus on implementing features rather than managing builds and deployments.