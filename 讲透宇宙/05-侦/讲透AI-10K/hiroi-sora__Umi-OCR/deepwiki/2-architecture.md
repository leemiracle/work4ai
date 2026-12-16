<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/py_src/imports/umi_log.py](UmiOCR-data/py_src/imports/umi_log.py)
- [UmiOCR-data/py_src/mission/mission.py](UmiOCR-data/py_src/mission/mission.py)
- [UmiOCR-data/py_src/mission/mission_ocr.py](UmiOCR-data/py_src/mission/mission_ocr.py)
- [UmiOCR-data/py_src/server/doc_server.py](UmiOCR-data/py_src/server/doc_server.py)
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py](UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py)
- [UmiOCR-data/py_src/utils/thread_pool.py](UmiOCR-data/py_src/utils/thread_pool.py)
- [UmiOCR-data/py_src/utils/utils.py](UmiOCR-data/py_src/utils/utils.py)
- [UmiOCR-data/qt_res/qml/Configs/Configs.qml](UmiOCR-data/qt_res/qml/Configs/Configs.qml)
- [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml](UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml)
- [UmiOCR-data/qt_res/qml/MainWindow/SystemTray.qml](UmiOCR-data/qt_res/qml/MainWindow/SystemTray.qml)
- [UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml](UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml)

</details>



This document describes the high-level architecture of Umi-OCR, detailing how its key components work together to provide OCR functionality through multiple interfaces. It covers the core systems, processing pipelines, and integration points that make up the application.

For detailed information about specific subsystems, refer to:
- [Mission System](#2.1) for in-depth details on the task management framework
- [Configuration System](#2.2) for details on the settings management
- [Internationalization System](#2.3) for information about language support

## High-Level Architecture Overview

Umi-OCR follows a modular architecture with multiple layers of abstraction. The application separates user interfaces from business logic and data processing, allowing for flexibility and extensibility.

### Key Components and Relationships

```mermaid
graph TD
    subgraph "User Interface Layer"
        GUI["GUI Interface (QML)"]
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end

    subgraph "Business Logic Layer"
        MissionSystem["Mission System"]
        ConfigSystem["Configuration System"]
        I18nSystem["Internationalization System"]
    end

    subgraph "OCR Processing Layer"
        OCREngine["OCR Engine"]
        TBPU["Text Block Post-Processing Unit"]
        IgnoreArea["Ignore Area Processor"]
    end

    GUI --> MissionSystem
    CLI --> MissionSystem
    HTTP --> MissionSystem

    MissionSystem --> OCREngine
    OCREngine --> TBPU
    TBPU --> IgnoreArea
    
    ConfigSystem --> MissionSystem
    ConfigSystem --> OCREngine
    ConfigSystem --> TBPU
    
    I18nSystem --> GUI
    I18nSystem --> CLI
    I18nSystem --> HTTP
```

Sources:
- [UmiOCR-data/README.md:65-74]()
- [UmiOCR-data/README_en.md:70-73]()
- [UmiOCR-data/py_src/mission/mission.py:1-15]()

### Communication Flow

The application follows a task-based approach where:

1. User interfaces create OCR tasks through the Mission System
2. The Mission System queues and processes tasks asynchronously
3. OCR engines perform text recognition on images
4. Post-processing arranges the recognized text into readable formats
5. Results are returned to the user interface

## Mission System Architecture

The Mission System is the core framework for handling asynchronous OCR tasks. It provides a unified approach to task queuing, execution, and result handling.

### Mission System Class Hierarchy

```mermaid
classDiagram
    class Mission {
        -_msnInfoDict : Dictionary
        -_msnListDict : Dictionary
        -_msnPausedDict : Dictionary
        -_msnMutex : QMutex
        -_schedulingMode : String
        +addMissionList(msnInfo, msnList)
        +stopMissionList(msnIDs)
        +pauseMissionList(msnIDs)
        +resumeMissionList(msnIDs)
        #msnPreTask(msnInfo)
        #msnTask(msnInfo, msn)
    }
    
    class MissionOCR {
        -_apiKey : String
        -_api : Object
        +addMissionList(msnInfo, msnList)
        +msnPreTask(msnInfo)
        +msnTask(msnInfo, msn)
        +setApi(apiKey, info)
    }
    
    class MissionDOC {
        +addMission(msnInfo, path, pageRange, pageList, password)
        +getDocInfo(path)
    }
    
    Mission <|-- MissionOCR
    Mission <|-- MissionDOC
```

Sources:
- [UmiOCR-data/py_src/mission/mission.py:15-302]()
- [UmiOCR-data/py_src/mission/mission_ocr.py:33-166]()

### Task Processing Flow

```mermaid
flowchart TD
    AddTask["addMissionList(msnInfo, msnList)"] --> TaskQueue["_msnListDict"]
    TaskQueue --> StartTask["_startMsns()"]
    StartTask --> ThreadPool["threadRun(_taskRun)"]
    ThreadPool --> PreTask["msnPreTask()"]
    PreTask --> ProcessTask["msnTask()"]
    ProcessTask --> Callback["onGet() Callback"]
    Callback --> CheckMore{"More Tasks?"}
    CheckMore -- "Yes" --> PreTask
    CheckMore -- "No" --> EndCallback["onEnd() Callback"]
```

The Mission System provides:
- Task queuing with priority handling
- Asynchronous execution through a thread pool
- Pause/resume functionality
- Progress tracking
- Graceful error handling

Sources:
- [UmiOCR-data/py_src/mission/mission.py:190-266]()
- [UmiOCR-data/py_src/utils/thread_pool.py:1-42]()

## OCR Processing Pipeline

The OCR processing pipeline handles the conversion of input images to structured text output, with multiple stages for recognition and formatting.

### OCR Pipeline Flow

```mermaid
flowchart LR
    Input["Input Source\n(Image/Screenshot/Document)"] --> MissionOCR["MissionOCR"]
    MissionOCR --> OCREngine["OCR Engine\n(PaddleOCR/RapidOCR)"]
    OCREngine --> RawBlocks["Raw Text Blocks"]
    RawBlocks --> TBPU["Text Block Post-Processing"]
    TBPU --> Parser["Layout Parser"]
    TBPU --> IgnoreArea["Ignore Area Processor"]
    Parser --> FormattedText["Formatted Text"]
    IgnoreArea --> FormattedText
    FormattedText --> Output["Output\n(Text/JSON/CSV)"]
```

Sources:
- [UmiOCR-data/py_src/mission/mission_ocr.py:94-114]()
- [UmiOCR-data/README.md:163-176]()

### OCR Engine Integration

Umi-OCR supports multiple OCR engines through a plugin architecture:
- PaddleOCR-json: High-accuracy OCR engine
- RapidOCR-json: Fast OCR engine with good performance

The OCR engines are loaded dynamically and provide a common API for text recognition.

### Text Post-Processing

After raw text recognition, the Text Block Post-Processing Unit (TBPU) performs several operations:
1. **Layout Parsing**: Arranges text blocks based on their position and content
2. **Ignore Region Filtering**: Removes text from user-defined areas (useful for excluding watermarks)
3. **Formatting**: Prepares text for output in different formats

Sources:
- [UmiOCR-data/py_src/mission/mission_ocr.py:105-113]()
- [UmiOCR-data/README.md:196-202]()

## Configuration System

The Configuration System manages all settings throughout the application, providing a flexible framework for storing and retrieving configuration values.

### Configuration System Structure

```mermaid
classDiagram
    class Configs {
        +category_ : String
        +configDict : Dictionary
        +originDict : Dictionary
        +valueDict : Dictionary
        +compDict : Dictionary
        +reload()
        +setValue(key, val)
        +getValue(key)
        +reset()
    }
    
    class GlobalConfigs {
        +ocrManager : OcrManager
        +utilsDicts : UtilsConfigDicts
        +changeShortcut(flag, position)
        +changeI18n(lang, old)
        +setOpengl(opt)
        +setServerPort(port)
    }
    
    class ScreenshotConfigs {
        +config : Dictionary
    }
    
    class BatchConfigs {
        +config : Dictionary
    }
    
    Configs <|-- GlobalConfigs
    Configs <|-- ScreenshotConfigs
    Configs <|-- BatchConfigs
```

Sources:
- [UmiOCR-data/qt_res/qml/Configs/Configs.qml:1-585]()
- [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:1-488]()

### Configuration Data Flow

```mermaid
flowchart TD
    ConfigDict["configDict\n(Nested Structure)"] --> InitConfig["initConfigDict()"]
    InitConfig --> OriginDict["originDict\n(Reference)"]
    InitConfig --> ValueDict["valueDict\n(Current Values)"]
    ValueDict --> UI["UI Components"]
    UI -- "User Changes" --> SetValue["setValue()"]
    SetValue --> OnChanged["onChangedFunc()"]
    OnChanged --> UpdateValue["Update valueDict"]
    UpdateValue --> Settings["Settings Storage"]
```

The Configuration System features:
- Hierarchical configuration structure
- Type-safe value access
- Change notification via callbacks
- Automatic UI generation from configuration definitions
- Persistent storage with auto-save

Sources:
- [UmiOCR-data/qt_res/qml/Configs/Configs.qml:159-277]()
- [UmiOCR-data/qt_res/qml/Configs/Configs.qml:298-354]()
- [UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml:1-93]()

## User Interface Architecture

Umi-OCR provides multiple user interfaces to accommodate different usage scenarios.

### UI Layer Components

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Interface"]
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "GUI Components"
        MainWindow["Main Window"]
        TabSystem["Tab System"]
        ScreenshotPage["Screenshot OCR Page"]
        BatchPage["Batch OCR Page"]
        DocPage["Document OCR Page"]
        QRPage["QR Code Page"]
        ConfigPage["Global Config Page"]
        SystemTray["System Tray"]
    end
    
    GUI --> MainWindow
    MainWindow --> TabSystem
    TabSystem --> ScreenshotPage
    TabSystem --> BatchPage
    TabSystem --> DocPage
    TabSystem --> QRPage
    TabSystem --> ConfigPage
    MainWindow --> SystemTray
    
    CLI --> MissionSystem
    HTTP --> MissionSystem
    
    ScreenshotPage --> MissionSystem
    BatchPage --> MissionSystem
    DocPage --> MissionSystem
    QRPage --> MissionSystem
```

Sources:
- [UmiOCR-data/qt_res/qml/MainWindow/SystemTray.qml:1-116]()
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py:1-125]()
- [UmiOCR-data/README.md:132-151]()

### GUI Architecture

The GUI is built with Qt/QML and follows a tab-based design:
- Main Window hosts the Tab System
- Each feature is implemented as a separate tab page
- Tab pages communicate with the backend via the Mission System
- System Tray provides background operation capabilities

### External Interfaces

Umi-OCR supports external integration through:

1. **Command Line Interface (CLI)**:
   - Provides scriptable access to OCR functionality
   - Supports batch processing
   - Can be used for automation

2. **HTTP API**:
   - RESTful API for remote access
   - Supports both OCR and document processing
   - Enables integration with third-party applications

Sources:
- [UmiOCR-data/README.md:89-90]()
- [UmiOCR-data/py_src/server/doc_server.py:382-531]()

## Internationalization System

The Internationalization System provides multilingual support throughout the application.

### I18n System Structure

```mermaid
graph TD
    I18nSystem["I18n System"] --> TranslationFiles["Translation Files"]
    I18nSystem --> LanguageDetector["System Language Detector"]
    
    TranslationFiles -- "Load" --> Translator["Translator"]
    LanguageDetector -- "Set Language" --> Translator
    
    Translator -- "Translate" --> QmlUI["QML UI Elements"]
    Translator -- "Translate" --> PythonMessages["Python Messages"]
    Translator -- "Translate" --> APIResponses["API Responses"]
```

Sources:
- [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:398-425]()
- [UmiOCR-data/README.md:141-146]()

The I18n System provides:
- Multilingual user interface
- Auto-detection of system language
- Runtime language switching
- Translation contributions via Weblate platform

## Logging System

The Logging System provides comprehensive logging capabilities for debugging and troubleshooting.

### Logging Architecture

```mermaid
classDiagram
    class LogManager {
        +create_logger(name)
        -_get_console_handler()
        -_get_json_handler()
    }
    
    class Logger {
        +debug(msg)
        +info(msg)
        +warning(msg)
        +error(msg)
        +critical(msg)
    }
    
    class JsonRotatingFileHandler {
        -_record_to_dict(record)
        +emit(record)
    }
    
    LogManager --> Logger
    Logger --> JsonRotatingFileHandler
```

Sources:
- [UmiOCR-data/py_src/imports/umi_log.py:1-271]()

The Logging System features:
- Multiple output destinations (console, JSON files)
- Configurable log levels
- Automatic log rotation
- Integration with QT logging framework
- Support for detailed error reporting

## Plugin Architecture

Umi-OCR uses a plugin system for OCR engines and other extensions.

```mermaid
graph TD
    PluginsConnector["PluginsConnector"] --> Init["init()"]
    Init --> LoadPlugins["Load Plugins"]
    LoadPlugins --> OCRPlugin["OCR Plugins"]
    OCRPlugin --> OcrManager["OcrManager"]
    OcrManager --> MissionOCR["MissionOCR"]
```

Sources:
- [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:345-366]()
- [UmiOCR-data/README.md:286-290]()

The plugin system provides:
- Dynamic loading of OCR engines
- Configurable engine parameters
- Error handling for plugin loading
- Support for multiple OCR engines

## Cross-Component Communication

Umi-OCR uses several mechanisms for communication between components:

1. **Direct Function Calls**: For synchronous operations within the same process
2. **Callbacks**: For asynchronous task completion notification
3. **Event System**: For loosely coupled component communication
4. **HTTP API**: For cross-process communication

### Mission-UI Communication

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Mission as "Mission System"
    participant OCR as "OCR Engine"
    
    UI->>Mission: addMissionList(msnInfo, msnList)
    Note right of UI: msnInfo contains callbacks
    Mission->>Mission: Queue task
    Mission->>OCR: Process image
    OCR-->>Mission: Return results
    Mission-->>UI: onGet(msnInfo, msn, result)
    Mission-->>UI: onEnd(msnInfo, status)
```

Sources:
- [UmiOCR-data/py_src/mission/mission.py:41-43]()
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py:70-124]()

## Concurrency Model

Umi-OCR uses a thread pool for concurrent task processing without blocking the UI.

```mermaid
graph TD
    UI["User Interface"] --> TaskSubmission["Task Submission"]
    TaskSubmission --> MissionSystem["Mission System"]
    MissionSystem --> ThreadPool["Global Thread Pool"]
    ThreadPool --> Worker1["Worker Thread 1"]
    ThreadPool --> Worker2["Worker Thread 2"]
    ThreadPool --> WorkerN["Worker Thread N"]
    Worker1 --> OCREngine["OCR Engine"]
    Worker2 --> OCREngine
    WorkerN --> OCREngine
```

Sources:
- [UmiOCR-data/py_src/utils/thread_pool.py:1-42]()
- [UmiOCR-data/py_src/mission/mission.py:181-186]()

The concurrency model features:
- Auto-expanding thread pool
- Task prioritization
- Asynchronous task execution
- UI responsiveness during processing

## Summary

Umi-OCR's architecture is built around several key principles:

1. **Modularity**: Components are designed with clear responsibilities and interfaces
2. **Extensibility**: The plugin system and mission framework allow for easy extension
3. **User Experience**: Multiple interfaces cater to different user needs
4. **Performance**: Asynchronous processing ensures UI responsiveness
5. **Internationalization**: Built-in multilingual support

This architecture enables Umi-OCR to provide efficient, flexible OCR functionality through a user-friendly interface while maintaining extensibility for future enhancements.

Sources:
- [UmiOCR-data/README.md:70-74]()
- [UmiOCR-data/README_en.md:70-73]()

---

