<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 4 Data Persistence · fetched 2026-11-16 -->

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

