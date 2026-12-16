<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 1 Overview · fetched 2026-11-16 -->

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

