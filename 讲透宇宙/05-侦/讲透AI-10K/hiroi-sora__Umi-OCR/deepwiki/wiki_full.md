# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/about.json](UmiOCR-data/about.json)
- [UmiOCR-data/py_src/imports/umi_about.py](UmiOCR-data/py_src/imports/umi_about.py)
- [UmiOCR-data/py_src/run.py](UmiOCR-data/py_src/run.py)
- [UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png](UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png)
- [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml](UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml)
- [UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml](UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml)

</details>



Umi-OCR is a free, open-source offline OCR (Optical Character Recognition) application designed with a modular architecture. This document provides a high-level overview of the system's purpose, architecture, and key components.

## Purpose and Scope

Umi-OCR aims to provide offline text recognition capabilities with multiple interfaces and processing modes. The software supports:

- Screenshot OCR for quick text capture
- Batch OCR for processing multiple images
- Document OCR for PDFs and other document formats 
- QR code recognition and generation

The application is designed to operate completely offline, requiring no internet connection, while supporting multiple platforms including Windows and Linux.

Sources: [README.md:15-78](), [README_en.md:15-74](), [README_ja.md:14-52]()

## System Architecture

Umi-OCR is built with a modular architecture that separates user interfaces, core processing systems, and output formatting.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "User Interfaces"
        gui["GUI Interface"]
        cli["Command Line Interface"]
        http["HTTP API"]
    end

    subgraph "Core Systems"
        mission["Mission System"]
        ocr["OCR Engine"]
        config["Configuration System"]
        i18n["Internationalization System"]
    end

    subgraph "OCR Features"
        screenshot["Screenshot OCR"]
        batch["Batch OCR"]
        doc["Document OCR"]
        qr["QR Code Processing"]
    end

    subgraph "Output Systems"
        text_proc["Text Post-Processing"]
        output["Output Formatters"]
    end

    gui --> mission
    cli --> mission
    http --> mission

    mission --> ocr
    mission --> screenshot
    mission --> batch
    mission --> doc
    mission --> qr

    screenshot --> ocr
    batch --> ocr
    doc --> ocr
    qr --> ocr

    ocr --> text_proc
    text_proc --> output

    config --> mission
    config --> ocr
    config --> text_proc
    config --> output

    i18n --> gui
    i18n --> cli
    i18n --> http
```

Sources: [README.md:79-146](), [README_en.md:75-134](), [UmiOCR-data/py_src/run.py:78-107]()

### Component Interaction

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        qml["QML UI Components"]
        cli["Command Line Interface"]
        http["HTTP API"]
    end
    
    subgraph "Business Logic Layer"
        tag_conn["TagPageConnector"]
        mission_conn["MissionConnector"]
        pubsub["PubSubConnector"]
        key_mouse["KeyMouseConnector"]
        plugins["PluginsConnector"]
        utils["UtilsConnector"]
        global_conf["GlobalConfigsConnector"]
        theme["ThemeConnector"]
        image["ImageConnector"]
        doc_preview["DocPreviewConnector"]
    end
    
    subgraph "Data Layer"
        ocr_engine["OCR Engine Plugins"]
        text_proc["Text Block Post-Processing"]
        output_fmt["Output Formatters"]
        file_sys["File System"]
    end
    
    qml <--> tag_conn
    qml <--> mission_conn
    qml <--> pubsub
    qml <--> key_mouse
    qml <--> utils
    qml <--> global_conf
    qml <--> theme
    qml <--> image
    qml <--> doc_preview
    
    cli <--> mission_conn
    http <--> mission_conn
    
    mission_conn --> ocr_engine
    image --> ocr_engine
    ocr_engine --> text_proc
    text_proc --> output_fmt
    output_fmt --> file_sys
    
    plugins <--> ocr_engine
```

Sources: [UmiOCR-data/py_src/run.py:78-107]()

## Key Components

### 1. Mission Management System

The Mission Management System handles task queuing, execution, and callback management. It provides a framework for processing OCR requests asynchronously with features like prioritization, pausing/resuming, and progress tracking.

Key components include:
- `Mission` base class for task management
- Specialized mission classes like `MissionOCR`, `MissionDOC`, and `MissionQRCode`
- Task lifecycle management and status reporting

Sources: [UmiOCR-data/py_src/run.py:80-82]()

### 2. OCR Engine System

The OCR engine system performs the actual text recognition from images. It supports multiple OCR engines through a plugin architecture.

Key features:
- Support for different OCR engines (PaddleOCR, RapidOCR)
- Text Block Post-Processing for arranging recognized text blocks
- Layout parsing for different text arrangements (horizontal, vertical)
- Ignore region functionality to exclude portions of images

Sources: [README.md:162-202](), [README_en.md:145-178]()

### 3. User Interface System

Umi-OCR provides multiple user interfaces:

#### GUI Interface

The GUI is built with Qt/QML and features a tabbed interface with different functional pages:

```mermaid
flowchart LR
    subgraph "Main Window"
        nav["Navigation Page"]
        tabs["Tab System"]
        tray["System Tray"]
    end
    
    subgraph "Functional Tabs"
        screenshot["Screenshot OCR"]
        batch["Batch OCR"]
        doc["Document OCR"]
        qr["QR Code"]
        settings["Global Settings"]
    end
    
    subgraph "UI Components"
        results_table["Results Table"]
        files_table["Files Table"]
        config_panel["Configuration Panel"]
        mission_ctrl["Mission Control Panel"]
    end
    
    nav --> tabs
    tabs --> screenshot
    tabs --> batch
    tabs --> doc
    tabs --> qr
    tabs --> settings
    
    screenshot --> results_table
    screenshot --> config_panel
    screenshot --> mission_ctrl
    
    batch --> files_table
    batch --> results_table
    batch --> config_panel
    batch --> mission_ctrl
    
    doc --> files_table
    doc --> config_panel
    doc --> mission_ctrl
    
    qr --> results_table
    qr --> config_panel
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml:12-135](), [README.md:147-161](), [README_en.md:135-144]()

#### Command Line Interface

The CLI allows for scripting and automation of OCR tasks from the command line.

Sources: [README.md:249-252](), [README_en.md:225-226](), [UmiOCR-data/py_src/run.py:142-149]()

#### HTTP API

The HTTP API enables integration with other applications and remote control of Umi-OCR functionality.

Sources: [README.md:249-252](), [README_en.md:225-226]()

### 4. Configuration System

The configuration system manages application settings at both global and feature-specific levels. It handles user preferences, OCR engine parameters, and interface settings.

Key features:
- Persistent storage of settings
- Default configurations for various components
- Live updating of settings throughout the application

Sources: [README.md:238-248](), [README_en.md:212-219](), [UmiOCR-data/py_src/run.py:88]()

### 5. Internationalization System

The internationalization system enables multilingual support throughout the application.

Key features:
- Multiple language support (Chinese, English, Japanese, etc.)
- Translation files management
- Automatic language detection based on system settings

Sources: [README.md:138-146](), [README_en.md:122-127](), [UmiOCR-data/py_src/run.py:92-110](), [UmiOCR-data/about.json:29-148]()

## Processing Workflow

The core workflow of Umi-OCR can be summarized as follows:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Mission as "Mission System"
    participant OCR as "OCR Engine"
    participant TextProc as "Text Processing"
    participant Output as "Output System"
    
    UI->>Mission: Create OCR task
    Mission->>OCR: Process image(s)
    OCR->>TextProc: Return recognized text blocks
    TextProc->>TextProc: Apply layout parsing
    TextProc->>TextProc: Apply ignore regions (if configured)
    TextProc->>Output: Format results
    Output->>Mission: Return formatted results
    Mission->>UI: Update UI with results
```

Sources: [README.md:154-161](), [README_en.md:139-144]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        screenshot["Screenshot Capture"]
        image_file["Image Files"]
        document["PDF/Document"]
        qr_input["QR Code Input"]
    end
    
    subgraph "Processing"
        mission["Mission Manager"]
        image_preproc["Image Preprocessing"]
        ocr_engine["OCR Engine"]
        text_process["Text Post-Processing"]
    end
    
    subgraph "Output"
        text_out["Text Output"]
        pdf_out["PDF Output"]
        json_out["JSON Output"]
        csv_out["CSV Output"]
    end
    
    screenshot --> mission
    image_file --> mission
    document --> mission
    qr_input --> mission
    
    mission --> image_preproc
    image_preproc --> ocr_engine
    ocr_engine --> text_process
    
    text_process --> text_out
    text_process --> pdf_out
    text_process --> json_out
    text_process --> csv_out
```

Sources: [README.md:182-190](), [README_en.md:162-166]()

## Extension Mechanisms

Umi-OCR is designed to be extensible through its plugin system, allowing for additional OCR engines and features to be integrated.

Key extension points:
- OCR engine plugins
- Text post-processing modules
- Output format handlers

For more details on the plugin system, refer to the [Plugin System](#6.1) page.

Sources: [README.md:257-264](), [README_en.md:229-236](), [UmiOCR-data/py_src/run.py:86]()

## Integration with Other Systems

Umi-OCR provides interfaces for integration with other systems:

- **Command Line Interface**: For scripting and automation. See [Command Line Interface](#3.2) for details.
- **HTTP API**: For remote control and integration with web applications. See [HTTP API](#3.3) for details.

Sources: [README.md:249-252](), [README_en.md:225-226]()

## Technology Stack

Umi-OCR is built using the following core technologies:

| Component | Technology |
|-----------|------------|
| Frontend | Qt/QML |
| Backend | Python |
| OCR Engines | PaddleOCR, RapidOCR |
| Runtime Packaging | PyStand (customized) |
| Supported Platforms | Windows, Linux |

Sources: [README.md:285-294](), [README_en.md:229-236](), [UmiOCR-data/py_src/run.py:1-10]()

---

# Page: Architecture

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

# Page: Mission System

# Mission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/mission/doc_preview_connector.py](UmiOCR-data/py_src/mission/doc_preview_connector.py)
- [UmiOCR-data/py_src/mission/mission.py](UmiOCR-data/py_src/mission/mission.py)
- [UmiOCR-data/py_src/mission/mission_doc.py](UmiOCR-data/py_src/mission/mission_doc.py)
- [UmiOCR-data/py_src/mission/mission_ocr.py](UmiOCR-data/py_src/mission/mission_ocr.py)
- [UmiOCR-data/py_src/ocr/output/output_pdf_layered.py](UmiOCR-data/py_src/ocr/output/output_pdf_layered.py)
- [UmiOCR-data/py_src/ocr/output/output_pdf_one_layer.py](UmiOCR-data/py_src/ocr/output/output_pdf_one_layer.py)
- [UmiOCR-data/py_src/server/doc_server.py](UmiOCR-data/py_src/server/doc_server.py)
- [UmiOCR-data/py_src/tag_pages/BatchDOC.py](UmiOCR-data/py_src/tag_pages/BatchDOC.py)
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py](UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py)
- [UmiOCR-data/py_src/utils/thread_pool.py](UmiOCR-data/py_src/utils/thread_pool.py)
- [UmiOCR-data/py_src/utils/utils.py](UmiOCR-data/py_src/utils/utils.py)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml)

</details>



The Mission System is the core task management framework in Umi-OCR that handles all asynchronous processing operations. It provides queuing, scheduling, and execution management for OCR tasks, whether from images, screenshots, or documents. This system serves as the bridge between the user interfaces (GUI, CLI, HTTP API) and the OCR engines, enabling efficient processing with features like prioritization, pausing/resuming, and progress tracking.

For information about OCR engines specifically, see [OCR Features](#4).

## Architecture Overview

The Mission System follows an object-oriented design with a base `Mission` class that provides the foundation, and specialized child classes for specific task types. All mission instances handle task queuing, execution, and callback management with thread safety.

```mermaid
classDiagram
    class Mission {
        -_msnInfoDict
        -_msnListDict
        -_msnPausedDict
        -_schedulingMode
        +addMissionList()
        +stopMissionList()
        +pauseMissionList()
        +resumeMissionList()
        +addMissionWait()
        #msnPreTask()
        #msnTask()
    }
    
    class MissionOCR {
        -_apiKey
        -_api
        +setApi()
        +addMissionList()
        #msnPreTask()
        #msnTask()
    }
    
    class MissionDOC {
        +addMission()
        #msnTask()
        +getDocInfo()
    }
    
    Mission <|-- MissionOCR
    Mission <|-- MissionDOC
```

Sources: [py_src/mission/mission.py](), [py_src/mission/mission_ocr.py](), [py_src/mission/mission_doc.py]()

## Core Concepts

### Task Organization Hierarchy

```mermaid
graph TD
    subgraph "Task Hierarchy"
        M["Mission Manager<br>(Global Singleton)"] --> ML["Mission List<br>(Queue of Tasks)"]
        ML --> MT["Mission Task<br>(Individual Work Unit)"]
    end
    
    subgraph "Example Instances"
        MO["MissionOCR<br>(Global Singleton)"] --> ML1["Mission List 1<br>(msnID: UUID)"]
        MO --> ML2["Mission List 2<br>(msnID: UUID)"]
        ML1 --> MT1["Task: Process image1.jpg"]
        ML1 --> MT2["Task: Process image2.jpg"]
        ML2 --> MT3["Task: Process screenshot.png"]
    end
```

Sources: [py_src/mission/mission.py:44-65]()

* **Mission Manager**: A global singleton instance (e.g., `MissionOCR`, `MissionDOC`) that manages multiple mission lists
* **Mission List**: A queue of tasks with the same callback handlers, identified by a unique ID (UUID)
* **Mission Task**: An individual unit of work (a single file to process, a single page to OCR, etc.)

### Callbacks System

The Mission System uses a callback-based approach to report progress and results:

| Callback | Called When | Parameters |
|----------|-------------|------------|
| `onStart` | Mission list begins processing | `msnInfo` |
| `onReady` | Before processing a single task | `msnInfo`, `msn` |
| `onGet` | After a task is completed | `msnInfo`, `msn`, `res` |
| `onEnd` | After all tasks in a list are completed | `msnInfo`, `msg` |

Sources: [py_src/mission/mission.py:42-53]()

### Task State Management

Each mission list can be in one of the following states:

* **waiting**: The initial state when a mission list is added
* **running**: The mission list is currently being processed
* **stop**: The mission list has been marked for stopping

Tasks can also be paused by moving them from the active dictionary to the paused dictionary.

Sources: [py_src/mission/mission.py:55](), [py_src/mission/mission.py:98-125]()

## Mission Base Class

The `Mission` base class (defined in `mission.py`) provides the core functionality for task management:

### Key Components

* `_msnInfoDict`: Dictionary storing mission information and callbacks
* `_msnListDict`: Dictionary storing lists of tasks to be processed
* `_msnPausedDict`: Dictionary storing paused mission lists
* `_schedulingMode`: Determines task scheduling policy ("1111" for round-robin, "1234" for sequential)
* `_msnMutex` and `_taskMutex`: Mutexes for thread safety

Sources: [py_src/mission/mission.py:16-26]()

### Core Methods

```mermaid
flowchart TD
    Client["Client Code"] -->|"1. addMissionList()"| Add["Add Mission to Queue"]
    Add --> Thread["Start Worker Thread"]
    Thread -->|"2. onStart()"| Client
    
    subgraph "Worker Thread"
        Loop["Task Processing Loop"]
        Loop -->|"For each task"| Ready["3. onReady()"]
        Ready --> Execute["4. Execute msnTask()"]
        Execute --> Get["5. onGet()"]
        Get --> Check{"More tasks?"}
        Check -->|"Yes"| Ready
        Check -->|"No"| End["6. onEnd()"]
    end
    
    Ready --> Client
    Get --> Client
    End --> Client
    
    Client -->|"pauseMissionList()"| Pause["Pause Mission"]
    Client -->|"resumeMissionList()"| Resume["Resume Mission"]
    Client -->|"stopMissionList()"| Stop["Stop Mission"]
```

Sources: [py_src/mission/mission.py:44-126](), [py_src/mission/mission.py:190-266]()

#### Public Methods

* `addMissionList(msnInfo, msnList)`: Adds a new mission list to the queue and returns a mission ID
* `stopMissionList(msnIDs)`: Stops specified mission lists
* `stopAllMissions()`: Stops all mission lists
* `pauseMissionList(msnIDs)`: Pauses specified mission lists
* `resumeMissionList(msnIDs)`: Resumes specified mission lists
* `addMissionWait(argd, msnList)`: Adds a mission list and waits for completion (synchronous)

Sources: [py_src/mission/mission.py:44-177]()

#### Protected Methods (to be overridden by subclasses)

* `msnPreTask(msnInfo)`: Called before task execution, can be overridden to update parameters
* `msnTask(msnInfo, msn)`: Implements actual task execution, must be overridden

Sources: [py_src/mission/mission.py:288-302]()

## Specialized Mission Classes

### MissionOCR

The `MissionOCR` class specializes the `Mission` base class for image OCR tasks:

#### Key Features

* Processes image inputs from files, bytes, or base64 data
* Integrates with OCR engine APIs
* Applies text block post-processing

```python
# Example usage in ScreenshotOCR.py
msnInfo = {
    "onStart": self._onStart,
    "onReady": self._onReady,
    "onGet": self._onGet,
    "onEnd": self._onEnd,
    "argd": configDict,
}
msnList = [{"bytes": bytesData, "imgID": imgID}]
msnID = MissionOCR.addMissionList(msnInfo, msnList)
```

Sources: [py_src/mission/mission_ocr.py](), [py_src/tag_pages/ScreenshotOCR.py:73-85]()

### MissionDOC

The `MissionDOC` class specializes the `Mission` base class for document OCR tasks:

#### Key Features

* Loads and processes documents using PyMuPDF
* Handles page ranges and specific page lists
* Extracts text and images from documents
* Manages document rotations and transformations
* Processes PDF, XPS, EPUB, MOBI, FB2, and CBZ formats

```python
# Example usage in BatchDOC.py
msnInfo = {
    "onStart": self._onStart,
    "onReady": self._onReady,
    "onGet": self._onGet,
    "onEnd": self._onEnd,
    "argd": self._docArgd,
}
msnID = MissionDOC.addMission(msnInfo, path, pageRange, password=password)
```

Sources: [py_src/mission/mission_doc.py](), [py_src/tag_pages/BatchDOC.py:129-157]()

## Task Execution Flow

The actual task execution happens in a worker thread managed by `_taskRun()` method:

```mermaid
sequenceDiagram
    participant Client
    participant Mission
    participant TaskRunner as "Task Runner Thread"
    participant OCREngine
    
    Client->>Mission: addMissionList(msnInfo, msnList)
    activate Mission
    Mission-->>Client: msnID
    Mission->>Mission: _startMsns()
    Mission->>TaskRunner: threadRun(_taskRun)
    deactivate Mission
    
    activate TaskRunner
    TaskRunner->>Client: onStart(msnInfo)
    
    loop For each task in mission list
        TaskRunner->>Client: onReady(msnInfo, msn)
        TaskRunner->>OCREngine: msnTask(msnInfo, msn)
        activate OCREngine
        OCREngine-->>TaskRunner: result
        deactivate OCREngine
        TaskRunner->>Client: onGet(msnInfo, msn, result)
    end
    
    TaskRunner->>Client: onEnd(msnInfo, "[Success]")
    deactivate TaskRunner
```

Sources: [py_src/mission/mission.py:190-270](), [py_src/utils/thread_pool.py]()

## Integration with User Interfaces

The Mission System integrates with all three user interfaces in Umi-OCR:

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI (QML)"]
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "Mission System"
        MissionOCR["MissionOCR"]
        MissionDOC["MissionDOC"]
    end
    
    GUI -->|"ScreenshotOCR.py"| MissionOCR
    GUI -->|"BatchDOC.qml/BatchDOC.py"| MissionDOC
    CLI -->|"CLI handlers"| MissionOCR
    CLI -->|"CLI handlers"| MissionDOC
    HTTP -->|"doc_server.py"| MissionDOC
    HTTP -->|"ocr_server.py"| MissionOCR
```

Sources: [py_src/tag_pages/ScreenshotOCR.py](), [py_src/tag_pages/BatchDOC.py](), [py_src/server/doc_server.py]()

### GUI Example: BatchDOC

The BatchDOC page uses `MissionDOC` to process document files:

1. User adds document files through the QML interface
2. The QML interface calls `msnDocs` in `BatchDOC.py`
3. `BatchDOC.py` sets up mission info with callbacks and parameters
4. It calls `MissionDOC.addMission` to submit the task
5. As tasks are processed, callbacks update the QML interface

Sources: [qt_res/qml/TabPages/BatchDOC/BatchDOC.qml:96-98](), [py_src/tag_pages/BatchDOC.py:24-46]()

### HTTP API Example

The HTTP API uses `MissionDOC` in `doc_server.py` to process documents:

1. Client uploads a document file via HTTP POST to `/api/doc/upload`
2. Server creates a `_DocUnit` which submits a task to `MissionDOC`
3. Client can check status via `/api/doc/result`
4. Client can retrieve results via `/api/doc/download`

Sources: [py_src/server/doc_server.py:394-567]()

## Scheduling Strategies

The Mission System supports two scheduling strategies:

* **"1111" (Round-robin)**: Takes one task from each mission list in turn, providing fair distribution
* **"1234" (Sequential)**: Completes all tasks in the first mission list before moving to the next

```python
# From mission.py
# 任务队列调度方式
# 1111 : 轮询调度，轮流取每个队列的第1个任务
# 1234 : 顺序调度，将首个队列所有任务处理完，再进入下一个队列
self._schedulingMode = "1111"
```

Sources: [py_src/mission/mission.py:26-27](), [py_src/mission/mission.py:201-207]()

MissionOCR uses the default "1111" mode, while MissionDOC overrides it to use "1234" mode:

```python
# From mission_doc.py
def __init__(self):
    super().__init__()
    self._schedulingMode = "1234"  # 调度方式：顺序
```

Sources: [py_src/mission/mission_doc.py:72-74]()

## Thread Safety

The Mission System uses `QMutex` for thread safety:

* `_msnMutex`: Protects access to mission dictionaries (`_msnInfoDict`, `_msnListDict`, and `_msnPausedDict`)
* `_taskMutex`: Protects access to the task runner thread object

```python
# Example from mission.py:
self._msnMutex.lock()  # 上锁
self._msnInfoDict[msnID] = msnInfo  # 添加任务信息
self._msnListDict[msnID] = msnList  # 添加任务队列
self._msnMutex.unlock()  # 解锁
```

Sources: [py_src/mission/mission.py:16-22](), [py_src/mission/mission.py:58-61]()

## Syncing Mechanisms

The Mission System provides both asynchronous and synchronous operation modes:

* **Asynchronous**: Using `addMissionList` with callbacks
* **Synchronous**: Using `addMissionWait` which blocks until completion

For synchronous operations, the system uses Python's `threading.Condition` to block the calling thread until the mission is complete:

```python
def addMissionWait(self, argd, msnList):
    # ...
    condition = Condition()  # 线程同步器
    # ...
    def _onEnd(msnInfo, msg):
        nonlocal endMsg
        endMsg = msg
        with condition:  # 释放线程阻塞
            condition.notify()
    # ...
    with condition:
        condition.wait()  # Block until _onEnd is called
```

Sources: [py_src/mission/mission.py:136-177]()

## Best Practices

When working with the Mission System:

1. **Set all callbacks**: Always provide implementations for `onStart`, `onReady`, `onGet`, and `onEnd` callbacks
2. **Handle mission states**: Implement proper handling for pause, resume, and stop operations
3. **Thread-safe callbacks**: Remember that callbacks are called from a worker thread, so UI updates should be marshaled to the main thread
4. **Error handling**: Check mission IDs for error prefixes (`[Error]`) when adding missions

Sources: [py_src/tag_pages/ScreenshotOCR.py:73-124](), [py_src/tag_pages/BatchDOC.py:131-165]()

## Summary

The Mission System is a powerful and flexible task management framework in Umi-OCR that:

* Provides asynchronous processing of OCR tasks
* Supports different task types through specialized classes
* Offers features like pausing, resuming, and stopping tasks
* Enables both GUI and API access to OCR functionality
* Ensures thread safety through mutex locking
* Supports different scheduling policies

This system forms the backbone of Umi-OCR's processing capabilities, enabling efficient and responsive OCR operations across different interfaces and use cases.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/imports/umi_log.py](UmiOCR-data/py_src/imports/umi_log.py)
- [UmiOCR-data/py_src/ocr/tbpu/__init__.py](UmiOCR-data/py_src/ocr/tbpu/__init__.py)
- [UmiOCR-data/py_src/ocr/tbpu/ignore_area.py](UmiOCR-data/py_src/ocr/tbpu/ignore_area.py)
- [UmiOCR-data/py_src/ocr/tbpu/parser_multi_none.py](UmiOCR-data/py_src/ocr/tbpu/parser_multi_none.py)
- [UmiOCR-data/py_src/ocr/tbpu/tbpu.py](UmiOCR-data/py_src/ocr/tbpu/tbpu.py)
- [UmiOCR-data/qt_res/qml/Configs/Configs.qml](UmiOCR-data/qt_res/qml/Configs/Configs.qml)
- [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml](UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml)
- [UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml](UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml)
- [UmiOCR-data/qt_res/qml/MainWindow/SystemTray.qml](UmiOCR-data/qt_res/qml/MainWindow/SystemTray.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml](UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml)

</details>



The Umi-OCR Configuration System provides a comprehensive framework for managing application settings at both global and component-specific levels. It handles configuration definition, storage, retrieval, and user interface generation for editing settings. This document explains the architecture, key components, and how to work with the configuration system.

For information about the Mission System which uses these configurations, see [Mission System](#2.1).

## Overview

The Configuration System in Umi-OCR follows a hierarchical structure with global settings and component-specific settings. It provides a declarative approach to defining configuration options, automatically generates UI components for editing these options, and handles persistent storage of settings.

```mermaid
flowchart TB
    subgraph "Configuration Architecture"
        GlobalConfigs["GlobalConfigs"] --> Configs["Configs (Base Class)"]
        ScreenshotConfigs["ScreenshotOCR Configs"] --> Configs
        BatchConfigs["BatchOCR Configs"] --> Configs
        DocConfigs["DocOCR Configs"] --> Configs
        QRConfigs["QRCode Configs"] --> Configs
        
        Configs --> Settings["Settings (Storage Backend)"]
        Configs --> ConfigUI["Auto-generated UI Components"]
        
        GlobalConfigs --> UtilsConfigDicts["Utilities & Common Config Patterns"]
        
        UtilsConfigDicts -.-> ScreenshotConfigs
        UtilsConfigDicts -.-> BatchConfigs
        UtilsConfigDicts -.-> DocConfigs
        UtilsConfigDicts -.-> QRConfigs
        
        GlobalConfigs --> OCRManager["OCR Manager"]
        OCRManager -.-> ScreenshotConfigs
        OCRManager -.-> BatchConfigs
        OCRManager -.-> DocConfigs
    end
```

Sources: [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml](), [UmiOCR-data/qt_res/qml/Configs/Configs.qml](), [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml]()

## Core Components

### Configs Base Class

The `Configs` QML component serves as the base class for all configuration management in Umi-OCR. It defines a structured approach to configuration definition, storage, and UI generation.

Key responsibilities:
- Managing configuration items as a nested dictionary
- Converting between nested and flat dictionary representations
- Saving/loading configuration to/from persistent storage
- Automatically generating UI components for editing configurations
- Handling validation and change events

```mermaid
classDiagram
    class Configs {
        +String category_
        +Object configDict
        +Component panelComponent
        +Boolean autoLoad
        +Object originDict
        +Object valueDict
        +Object compDict
        +Boolean advanced
        +reload()
        +reset()
        +getValue(key)
        +setValue(key, val, updateUI, saveNow)
        +getValueDict()
        +getOriginDict()
    }
    
    class Settings_ {
        +String category
        +setValue(key, value)
        +value(key, defaultValue)
        +sync()
    }
    
    Configs --> Settings_ : uses
```

Sources: [UmiOCR-data/qt_res/qml/Configs/Configs.qml:1-142]()

### Configuration Definition

Configuration items are defined in a nested dictionary format (`configDict`) with specific structures for different types of settings:

```mermaid
flowchart TD
    subgraph "Configuration Item Types"
        boolean["Boolean\n(Switches)"]
        text["Text\n(Input Fields)"]
        number["Number\n(Numeric Inputs)"]
        enum["Enum\n(Dropdowns)"]
        file["File\n(File/Dir Selectors)"]
        hotkey["Hotkey\n(Keyboard Shortcuts)"]
        buttons["Buttons\n(UI Actions)"]
        var["Variable\n(Internal State)"]
        group["Group\n(Container)"]
    end
```

A configuration definition looks like:

```javascript
configDict: {
    "group1": {
        "title": "Group Title",
        "type": "group",
        
        "boolOption": {
            "title": "Boolean Option",
            "default": true,
            "onChanged": (newVal, oldVal) => { /* handle change */ }
        },
        
        "enumOption": {
            "title": "Dropdown Option",
            "optionsList": [
                ["value1", "Display Name 1"],
                ["value2", "Display Name 2"]
            ],
            "default": "value1"
        }
        // ... other options
    }
}
```

Sources: [UmiOCR-data/qt_res/qml/Configs/Configs.qml:5-78]()

### Global Configuration

The `GlobalConfigs` component extends the base `Configs` class to provide application-wide settings. It maintains configurations for:

- Shortcuts and quick access
- User interface and appearance
- Window behavior
- Screenshot functionality
- Server settings for inter-process communication
- Logging configuration
- OCR engine settings

```mermaid
classDiagram
    class GlobalConfigs {
        +OcrManager ocrManager
        +UtilsConfigDicts utilsDicts
        +Boolean isPortInit
        +Component fontPanel
        +initPlugins()
        +changeShortcut(flag, position)
        +askRebootApp(msg)
        +changeI18n(lang, old)
        +getOpengl()
        +setOpengl(opt)
        +setServerPort(port)
        +setRealPort(port1)
    }
    
    Configs <|-- GlobalConfigs
    GlobalConfigs --> OcrManager : contains
    GlobalConfigs --> UtilsConfigDicts : contains
    GlobalConfigs --> GlobalConfigsConnector : uses
    GlobalConfigs --> PluginsConnector : uses
```

Sources: [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:1-35](), [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:300-325]()

### Component-Specific Configurations

Each functional component in Umi-OCR (e.g., ScreenshotOCR, BatchOCR) has its own configuration instance that extends the base `Configs` class. These configurations:

1. Inherit the behavior and structure from the base class
2. Define component-specific settings
3. May incorporate some global settings or utilities

Examples:
- ScreenshotOcrConfigs: Configures screenshot OCR behavior, hotkeys, and post-processing
- BatchOCRConfigs: Configures batch processing, file handling, and output formats

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml]()

## Configuration Storage and Retrieval

### Storage Backend

Configurations are persistently stored using a `Settings_` component that interfaces with the underlying storage system. The storage is organized by categories, with each configuration instance having its own category.

Key operations:
- Loading values with defaults: `settings.value(key, defaultValue)`
- Saving values: `settings.setValue(key, value)`
- Synchronizing with storage: `settings.sync()`

### Key-Value Management

Internally, the configuration system maintains three dictionaries:
- `originDict`: Original configuration definitions
- `valueDict`: Current values of configuration items
- `compDict`: References to UI components for each configuration item

Retrieving and updating configuration values:
- Get value: `getValue(key)`
- Set value: `setValue(key, value, updateUI, saveNow)`

The system also provides optimized storage with caching to reduce disk writes.

Sources: [UmiOCR-data/qt_res/qml/Configs/Configs.qml:130-368]()

## Automatic UI Generation

One of the powerful features of the Configuration System is its ability to automatically generate UI components for editing configuration values.

```mermaid
flowchart TD
    subgraph "Configuration UI Generation"
        configDict["Configuration Dictionary"] --> parseConfig["Parse Configuration"]
        parseConfig --> createComponents["Create UI Components"]
        createComponents --> scrollView["Scrollable View"]
        createComponents --> groups["Configuration Groups"]
        createComponents --> fields["Configuration Fields"]
        
        fields --> boolUI["Boolean Switches"]
        fields --> textUI["Text Fields"]
        fields --> numberUI["Number Inputs"]
        fields --> enumUI["Dropdown Selectors"]
        fields --> fileUI["File Selectors"]
        fields --> hotkeyUI["Hotkey Inputs"]
        fields --> buttonsUI["Button Groups"]
    end
```

The UI generation process:
1. Parses the configuration dictionary
2. Creates appropriate UI components for each configuration item
3. Organizes them into a structured, hierarchical view
4. Handles value binding and change events

Components support:
- Validation of input
- Automatic updates when values change
- Advanced mode (showing/hiding advanced options)
- Folding/unfolding of option groups

Sources: [UmiOCR-data/qt_res/qml/Configs/Configs.qml:370-988]()

## Configuration Integration with Subsystems

### OCR Engine Integration

The global configuration provides an OCR manager that handles OCR engine settings. Component-specific configurations can access these settings through the global configuration.

```javascript
// Example from ScreenshotOcrConfigs.qml
"ocr": qmlapp.globalConfigs.ocrManager.deploy(this, "ocr")
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml:13](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml:14]()

### Text Processing Configuration

OCR results go through a Text Block Processing Unit (TBPU) system that can be configured through the configuration system:

```mermaid
flowchart LR
    subgraph "Text Processing Configuration Flow"
        config["Component Config"] --> tbpuConfig["TBPU Configuration"]
        tbpuConfig --> parserKey["Parser Key\n(e.g., 'multi_para')"]
        parserKey --> tbpuModule["TBPU Module"]
        tbpuModule --> parserClass["Parser Class"]
        
        OCRResult["OCR Result"] --> parserClass
        parserClass --> ProcessedText["Processed Text"]
    end
```

The TBPU parser can be configured through the configuration UI, which then selects the appropriate parser implementation.

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml:16-21](), [UmiOCR-data/py_src/ocr/tbpu/__init__.py:1-32]()

### Logging System Integration

The global configuration includes settings for the logging system, which are passed to the Python-side logging implementation:

```mermaid
flowchart TB
    subgraph "Logging Configuration Flow"
        logConfig["Logging Configuration"] --> saveLogLevel["Save Log Level Setting"]
        saveLogLevel --> callPyFunc["Call Python Function"]
        callPyFunc --> pyLogModule["umi_log.py"]
        pyLogModule --> changeLogLevel["change_save_log_level()"]
        changeLogLevel --> loggerSettings["Logger Settings"]
    end
```

Sources: [UmiOCR-data/qt_res/qml/Configs/GlobalConfigs.qml:240-273](), [UmiOCR-data/py_src/imports/umi_log.py:257-265]()

## Global Configuration UI

The global configuration has its own dedicated UI page that allows users to edit global settings.

```mermaid
flowchart TB
    subgraph "Global Configuration UI Flow"
        GlobalConfigsPage["Global Configs Page"] --> DoubleRowLayout["Split Panel Layout"]
        DoubleRowLayout --> LeftPanel["Category List Panel"]
        DoubleRowLayout --> RightPanel["Settings Panel"]
        
        RightPanel --> ConfigUIComponents["Auto-generated Config Components"]
        LeftPanel --> CategoryButtons["Category Selection Buttons"]
        CategoryButtons -->|"Click"| ScrollToCategory["Scroll to Category in Settings Panel"]
    end
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/GlobalConfigsPage/GlobalConfigsPage.qml]()

## Common Configuration Patterns

The system provides a set of common configuration patterns through the `UtilsConfigDicts` component, which can be reused across different component-specific configurations:

```javascript
// Example usage in BatchOCRConfigs.qml
"postTaskActions": qmlapp.globalConfigs.utilsDicts.getPostTaskActions(),
"simpleNotificationType": qmlapp.globalConfigs.utilsDicts.getSimpleNotificationType()
```

Common patterns include:
- Post-task actions (e.g., shutdown, sleep)
- Text post-processing options
- Notification type settings

Sources: [UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml:118-125]()

## Usage Examples

### Defining a New Configuration

To create a new configuration module for a component:

1. Create a QML file extending Configs
2. Define a unique category name
3. Define the configuration dictionary structure
4. Use the configuration in your component

```javascript
// MyComponentConfigs.qml
import "../Configs"

Configs {
    category_: "MyComponent"
    
    configDict: {
        "group1": {
            "title": "My Settings Group",
            "type": "group",
            
            "option1": {
                "title": "Option 1",
                "default": true,
                "onChanged": (newVal, oldVal) => {
                    // Handle change
                }
            }
            // More options...
        }
    }
}
```

### Accessing Configuration Values

To access configuration values in your component:

```javascript
// In your component
property var configs: MyComponentConfigs { }

// Access a value
function doSomething() {
    const value = configs.getValue("group1.option1")
    // Use the value...
}

// Set a value
function updateSetting(newValue) {
    configs.setValue("group1.option1", newValue, true)  // true = update UI
}
```

## Conclusion

The Configuration System in Umi-OCR provides a flexible and powerful way to manage application settings. It combines declarative configuration definitions with automatic UI generation and persistent storage. This approach makes it easy to add, modify, and access configuration options throughout the application while maintaining a consistent user experience.

For components that use configurations as part of a task or mission, see the [Mission System](#2.1) documentation.

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/i18n/en_US.qm](UmiOCR-data/i18n/en_US.qm)
- [UmiOCR-data/i18n/ja_JP.qm](UmiOCR-data/i18n/ja_JP.qm)
- [UmiOCR-data/i18n/zh_TW.qm](UmiOCR-data/i18n/zh_TW.qm)
- [UmiOCR-data/py_src/imports/plugin_i18n.py](UmiOCR-data/py_src/imports/plugin_i18n.py)
- [UmiOCR-data/py_src/utils/app_opengl.py](UmiOCR-data/py_src/utils/app_opengl.py)
- [UmiOCR-data/py_src/utils/i18n_configs.py](UmiOCR-data/py_src/utils/i18n_configs.py)
- [UmiOCR-data/qt_res/qml/Widgets/MissionCtrlPanel.qml](UmiOCR-data/qt_res/qml/Widgets/MissionCtrlPanel.qml)
- [dev-tools/i18n/lupdate_all.py](dev-tools/i18n/lupdate_all.py)
- [dev-tools/i18n/plugins_tr.py](dev-tools/i18n/plugins_tr.py)
- [dev-tools/i18n/release/en_US.ts](dev-tools/i18n/release/en_US.ts)
- [dev-tools/i18n/release/fr_FR.ts](dev-tools/i18n/release/fr_FR.ts)
- [dev-tools/i18n/release/ja_JP.ts](dev-tools/i18n/release/ja_JP.ts)
- [dev-tools/i18n/release/ko_KR.ts](dev-tools/i18n/release/ko_KR.ts)
- [dev-tools/i18n/release/pt.ts](dev-tools/i18n/release/pt.ts)
- [dev-tools/i18n/release/ru_RU.ts](dev-tools/i18n/release/ru_RU.ts)
- [dev-tools/i18n/release/ta.ts](dev-tools/i18n/release/ta.ts)
- [dev-tools/i18n/release/uz.ts](dev-tools/i18n/release/uz.ts)
- [dev-tools/i18n/release/vi.ts](dev-tools/i18n/release/vi.ts)
- [dev-tools/i18n/release/zh_TW.ts](dev-tools/i18n/release/zh_TW.ts)

</details>



The Internationalization (i18n) System in Umi-OCR enables multilingual support throughout the application, allowing users from different regions to use the software in their preferred language. This system manages the translation of UI text, error messages, and other content from the default language (Simplified Chinese) to various supported languages.

For information on how to configure language settings as a user, see [Global Configuration System](#2.2).

## Overview

Umi-OCR uses Qt's internationalization framework, which provides tools for marking translatable text, generating translation files, and loading translations at runtime. The system supports multiple languages, with translations stored in XML-based `.ts` files that are compiled to binary `.qm` files for runtime use.

```mermaid
graph TD
    A["User Interface"] -->|"Uses qsTr() for text"| B["Translation System"]
    B --> C["Language Selection"]
    C --> D["QTranslator"]
    D --> E["Translation Files (.qm)"]
    E --> F["Display Translated Text"]
    
    G["Development Process"] -->|"Extract strings"| H["lupdate_all.py"]
    H --> I["Translation Files (.ts)"]
    I -->|"Human translation"| J["Translated .ts Files"]
    J -->|"Compile"| E
```

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py](), [dev-tools/i18n/lupdate_all.py]()

## Supported Languages

Umi-OCR currently supports the following languages:

| Language Code | Language Name | Translation Status |
|---------------|---------------|-------------------|
| zh_CN         | 简体中文 (Simplified Chinese) | Default language |
| zh_TW         | 繁體中文 (Traditional Chinese) | Complete |
| en_US         | English | Complete |
| ja_JP         | 日本語 (Japanese) | Complete |
| ru_RU         | Русский (Russian) | Complete |
| pt            | Português (Portuguese) | Complete |
| fr_FR         | Français (French) | Complete |
| ta            | தமிழ் (Tamil) | Partial |
| uz            | O'zbek (Uzbek) | Partial |
| vi            | Tiếng Việt (Vietnamese) | Partial |

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py:16-43](), [dev-tools/i18n/lupdate_all.py:9-25]()

## System Architecture

The i18n system is structured around several key components that work together to provide multilingual support throughout the application.

### Components and Files Structure

```mermaid
graph TD
    A["i18n_configs.py"] -->|"Defines language settings"| B["Language Configuration"]
    B -->|"Maps language codes"| C["Language Mapping"]
    B -->|"Sets default language"| D["Default Language (zh_CN)"]
    
    E["QTranslator"] -->|"Loads translations"| F["Translation Files"]
    F -->|".qm files"| G["Runtime Translations"]
    F -->|".ts files"| H["Development Translations"]
    
    I["lupdate_all.py"] -->|"Updates"| H
    
    J["UI Components"] -->|"qsTr() function"| K["Translatable Text"]
    K -->|"Processed by"| E
```

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py](), [dev-tools/i18n/lupdate_all.py]()

### Translation Files Organization

Translation files are stored in the `i18n` directory and follow a specific naming convention based on language codes.

```mermaid
graph LR
    A["UmiOCR-data/i18n/"] --> B["en_US.qm"]
    A --> C["zh_TW.qm"]
    A --> D["ja_JP.qm"]
    A --> E["Other languages..."]
    
    F["dev-tools/i18n/release/"] --> G["en_US.ts"]
    F --> H["zh_TW.ts"]
    F --> I["ja_JP.ts"]
    F --> J["Other languages..."]
```

Sources: [UmiOCR-data/i18n/en_US.qm](), [UmiOCR-data/i18n/zh_TW.qm](), [UmiOCR-data/i18n/ja_JP.qm](), [dev-tools/i18n/release/en_US.ts](), [dev-tools/i18n/release/zh_TW.ts](), [dev-tools/i18n/release/ja_JP.ts]()

## Language Management

### Language Code Mapping

The system defines a mapping of language codes to their display names, with provisions for regional variants of the same language. For instance, different variants of Chinese (zh_HK, zh_MO) are mapped to either Simplified (zh_CN) or Traditional Chinese (zh_TW).

```mermaid
graph TD
    subgraph "Primary Languages"
        A["zh_CN (Simplified Chinese)"]
        B["zh_TW (Traditional Chinese)"]
        C["en_US (English)"]
        D["ja_JP (Japanese)"]
        E["ru_RU (Russian)"]
        F["pt (Portuguese)"]
    end
    
    subgraph "Variants Mapping"
        G["zh (Maps to zh_CN)"]
        H["zh_HK, zh_MO, zh_SG (Map to zh_TW)"]
        I["en, en_GB, en_AU, en_CA (Map to en_US)"]
        J["ru (Maps to ru_RU)"]
        K["pt_BR, pt_PT (Map to pt)"]
    end
    
    G --> A
    H --> B
    I --> C
    J --> E
    K --> F
```

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py:16-43]()

### Default Language

The default language for Umi-OCR is Simplified Chinese (zh_CN), which is the language used in the original source code with `qsTr()` markers. All other languages are translations of this default language.

```python
DefaultLang = "zh_CN"  # 默认语言，项目中qsTr()标记的原生语言，无翻译文件。
```

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py:11]()

## Translation Process

### Development Workflow

The translation process involves several steps, from marking strings for translation in the code to delivering translated content to users.

```mermaid
flowchart TD
    A["Developer marks text with qsTr()"] --> B["Run lupdate_all.py"]
    B --> C["Generate/Update .ts files"]
    C --> D["Translators edit .ts files"]
    D --> E["Compile .ts to .qm"]
    E --> F["Package .qm files with application"]
    F --> G["Runtime loading of translations"]
```

Sources: [dev-tools/i18n/lupdate_all.py]()

### Translation File Format

Translation files are XML-based with a specific structure. Here's a simplified example of a translation entry:

```xml
<context>
    <name>About</name>
    <message>
        <location filename="../../../UmiOCR-data/qt_res/qml/TabPages/About/About.qml" line="44"/>
        <source>开源、免费的离线OCR软件</source>
        <translation>An opensource, free offline OCR software</translation>
    </message>
</context>
```

Sources: [dev-tools/i18n/release/en_US.ts:4-66]()

## Runtime Implementation

### Loading Translations

At runtime, the application determines the user's preferred language, loads the appropriate translation file, and installs it into the Qt application to enable automatic translation of UI elements.

```mermaid
sequenceDiagram
    participant App as Application
    participant Config as i18n_configs
    participant QTrans as QTranslator
    participant UI as UI Components

    App->>Config: Request language list
    Config-->>App: Return available languages
    App->>Config: Select language
    Config->>QTrans: Create translator
    QTrans->>Config: Load .qm file
    Config->>App: Install translator
    App->>UI: Refresh UI with new translations
    UI-->>App: Display translated text
```

Sources: [UmiOCR-data/py_src/utils/i18n_configs.py](), [UmiOCR-data/py_src/imports/plugin_i18n.py]()

### Language Switching

The system supports dynamic language switching, allowing users to change the application language without restarting. This is implemented through reloading translations and refreshing UI components.

## Integration with UI

### QML Integration

In QML files, translatable text is marked using the `qsTr()` function. This makes the text available for extraction and translation.

```qml
// Example from About.qml
Text {
    text: qsTr("开源、免费的离线OCR软件")
}
```

When the application runs with a non-default language selected, the `qsTr()` function returns the translated text from the loaded translation file.

Sources: [dev-tools/i18n/release/en_US.ts:7-9]()

### UI Language Settings

Users can change the application language through the global settings interface, which updates the language configuration and triggers a reload of translations.

## Maintenance and Updates

### Adding a New Language

To add support for a new language:

1. Add the language code and name to the `LanguageCodes` dictionary in `i18n_configs.py`
2. Add the language to the `LangList` in `lupdate_all.py`
3. Run `lupdate_all.py` to generate the initial empty .ts file
4. Translate the strings in the .ts file
5. Compile the .ts file to a .qm file
6. Include the .qm file in the application package

### Updating Translations

When new translatable text is added to the application:

1. Run `lupdate_all.py` to update all .ts files with new strings
2. Translators update the translations for the new strings
3. Compile the updated .ts files to .qm files
4. Package the updated .qm files with the application

Sources: [dev-tools/i18n/lupdate_all.py]()

## Collaboration with Translators

Translations are managed through an online translation platform (Weblate), which provides a web interface for translators to contribute translations without needing to understand the technical details of the application.

```
# git push 后，在线编辑：
# https://hosted.weblate.org/projects/umi-ocr/ui/
```

Sources: [dev-tools/i18n/lupdate_all.py:2-3]()

## Conclusion

The internationalization system in Umi-OCR provides a robust framework for delivering the application in multiple languages, with streamlined processes for adding and updating translations. The system builds on Qt's internationalization capabilities, with custom extensions to handle language mapping and translation management specific to the application's needs.

The combination of well-structured translation files, clear language mapping, and integration with online translation platforms makes it straightforward to maintain existing translations and add support for new languages as the user base expands.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/mission/mission_qrcode.py](UmiOCR-data/py_src/mission/mission_qrcode.py)
- [UmiOCR-data/py_src/server/cmd_client.py](UmiOCR-data/py_src/server/cmd_client.py)
- [UmiOCR-data/py_src/server/cmd_server.py](UmiOCR-data/py_src/server/cmd_server.py)
- [UmiOCR-data/py_src/server/ocr_server.py](UmiOCR-data/py_src/server/ocr_server.py)
- [UmiOCR-data/py_src/server/qrcode_server.py](UmiOCR-data/py_src/server/qrcode_server.py)
- [UmiOCR-data/py_src/server/web_server.py](UmiOCR-data/py_src/server/web_server.py)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml](UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml)
- [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml](UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml)

</details>



This page documents the different user interfaces available in Umi-OCR and how they interact with the core system components. Umi-OCR provides three distinct interfaces for user interaction: a graphical user interface (GUI), a command line interface (CLI), and an HTTP API. Each interface serves different use cases while accessing the same underlying OCR functionality.

For information about the core architecture that these interfaces interact with, see [Architecture](#2).

## Interface Architecture Overview

The following diagram illustrates how the three user interfaces connect to the core systems of Umi-OCR:

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        GUI["GUI Interface\n(Qt/QML)"]
        CLI["Command Line Interface\n(cmd_server.py)"]
        HTTP["HTTP API\n(web_server.py)"]
    end
    
    subgraph "Core Systems"
        Mission["Mission Management System"]
        OCR["OCR Engine"]
        Config["Configuration System"]
    end
    
    User --> GUI
    User --> CLI
    User --> HTTP
    
    GUI --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    GUI --> Config
    CLI --> Config
    HTTP --> Config
    
    Mission --> OCR
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](), [UmiOCR-data/py_src/server/cmd_server.py](), [UmiOCR-data/py_src/server/web_server.py]()

### User Interface Comparison

| Interface | Primary Use Case | Implementation | Access Method |
|-----------|-----------------|----------------|---------------|
| GUI | Interactive desktop usage | Qt/QML | Desktop application |
| CLI | Scripting & automation | Python argparse | Command line arguments |
| HTTP API | Integration with other applications | Bottle web framework | HTTP requests |

## 1. GUI Interface

The GUI is built with Qt/QML and uses a tab-based design where each tab represents a specific functional module. 

### GUI Component Architecture

```mermaid
graph TD
    subgraph "Main Window Components"
        MainWindow["MainWindow"]
        TabViewManager["TabViewManager"]
        SystemTray["System Tray Integration"]
    end
    
    subgraph "Tab Pages"
        ScreenshotOCR["ScreenshotOCR\n(Screenshot OCR)"]
        BatchOCR["BatchOCR\n(Batch Image OCR)"]
        QRCode["QRCode\n(QR Code Processing)"]
        DocOCR["DocOCR\n(Document OCR)"]
    end
    
    subgraph "Shared UI Components"
        ResultsTableView["ResultsTableView\n(OCR Results Display)"]
        FilesTableView["FilesTableView\n(File List Management)"]
        ConfigsPanel["Configuration Panel"]
        MissionCtrlPanel["Mission Control Panel"]
        DoubleSwitchable["DoubleSwitchableLayout\n(Split Panel)"]
    end
    
    MainWindow --> TabViewManager
    MainWindow --> SystemTray
    
    TabViewManager --> ScreenshotOCR
    TabViewManager --> BatchOCR
    TabViewManager --> QRCode
    TabViewManager --> DocOCR
    
    ScreenshotOCR --> ResultsTableView
    ScreenshotOCR --> ConfigsPanel
    ScreenshotOCR --> DoubleSwitchable
    
    BatchOCR --> FilesTableView
    BatchOCR --> ResultsTableView 
    BatchOCR --> ConfigsPanel
    BatchOCR --> MissionCtrlPanel
    
    QRCode --> ResultsTableView
    QRCode --> ConfigsPanel
    QRCode --> DoubleSwitchable
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml]()

### Tab Pages

Each tab page in the GUI implements a specific functional module and is defined as a QML component that extends `TabPage`. The main tab pages include:

1. **Screenshot OCR** (`ScreenshotOCR.qml`)
   - Provides functionality for capturing screen regions and performing OCR
   - Supports OCR on clipboard images
   - Features a dual-panel interface showing the image and text results

2. **Batch OCR** (`BatchOCR.qml`)
   - Processes multiple images in batch mode
   - Uses a file table to manage image queue
   - Provides mission control for batch processing

3. **QR Code** (`QRCode.qml`)
   - Scans QR codes from images
   - Generates QR codes from text
   - Displays scanning results and image previews

4. **Document OCR** (not shown in provided files)
   - Processes PDF and other document formats

### Common UI Components

Several UI components are reused across different tab pages:

1. **ResultsTableView**
   - Displays OCR results in a tabular format
   - Used in Screenshot OCR, Batch OCR, and QR Code pages

2. **FilesTableView** (`FilesTableView.qml`)
   - Manages lists of files for processing
   - Supports file selection, drag and drop, and operation buttons
   - Used primarily in Batch OCR

3. **DoubleSwitchableLayout**
   - Implements a dual-panel layout that can switch between horizontal and vertical orientations
   - Used in Screenshot OCR and QR Code pages

4. **MissionCtrlPanel**
   - Provides buttons to start, pause, resume, and stop OCR missions
   - Used in Batch OCR for controlling batch processing

5. **Configuration Panels**
   - Each tab page has its own configuration component (e.g., `ScreenshotOcrConfigs`)
   - Manages feature-specific settings

### GUI-Backend Communication

The GUI communicates with the backend Python modules through:

1. **Python Call Interface**
   - Each TabPage has a `callPy` method to invoke Python functions
   - Example from ScreenshotOCR.qml: `tabPage.callPy("ocrImgID", clipID, configDict)`

2. **Event System**
   - Uses a publish-subscribe pattern with `PubSubService`
   - Tab pages subscribe to events using `subscribeGroup` and unsubscribe using `unsubscribeGroup`
   - Example from ScreenshotOCR.qml:
     ```qml
     qmlapp.pubSub.subscribeGroup("<<screenshot>>", this, "screenshot", ctrlKey)
     ```

3. **SystemTray Integration**
   - GUI components can add menu items to the system tray
   - Example from ScreenshotOCR.qml:
     ```qml
     qmlapp.systemTray.addMenuItem("<<screenshot>>", qsTr("屏幕截图"), screenshot)
     ```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:141-160](), [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml]()

## 2. Command Line Interface

The Command Line Interface allows users to control Umi-OCR and perform OCR operations through command-line arguments. It's implemented in `cmd_server.py` and `cmd_client.py`.

### CLI Architecture

```mermaid
graph TD
    subgraph "CLI Components"
        CmdClient["CmdClient\n(cmd_client.py)"]
        CmdServer["CmdServer\n(cmd_server.py)"]
        CmdActuator["CmdActuator\n(Command Execution)"]
    end
    
    subgraph "Command Categories"
        WindowCtrl["Window Control\n--show, --hide, --quit"]
        OCRCmd["OCR Operations\n--screenshot, --clipboard, --path"]
        QRCmd["QR Code Operations\n--qrcode_create, --qrcode_read"]
        PageMgmt["Page Management\n--all_pages, --add_page, --del_page"]
        ModuleCall["Module Calls\n--call_py, --call_qml"]
    end
    
    subgraph "Backend Integration"
        ModuleDict["Module Dictionary\n(py and qml modules)"]
        MissionSys["Mission System"]
    end
    
    User["User"] --> CmdClient
    CmdClient --> CmdServer
    CmdServer --> CmdActuator
    
    CmdActuator --> WindowCtrl
    CmdActuator --> OCRCmd
    CmdActuator --> QRCmd
    CmdActuator --> PageMgmt
    CmdActuator --> ModuleCall
    
    CmdActuator --> ModuleDict
    OCRCmd --> MissionSys
    QRCmd --> MissionSys
```

Sources: [UmiOCR-data/py_src/server/cmd_server.py](), [UmiOCR-data/py_src/server/cmd_client.py]()

### Command Structure

The CLI uses Python's `argparse` to parse command-line arguments. The available commands are grouped into several categories:

#### Basic Window Control

```
Umi-OCR --show       # Make the app appear in the foreground
Umi-OCR --hide       # Hide app in the background
Umi-OCR --quit       # Quit app
```

#### OCR Operations

```
Umi-OCR --screenshot                          # Screenshot OCR
Umi-OCR --screenshot screen=0 rect=0,0,500,500 # Screenshot specific area
Umi-OCR --clipboard                           # Clipboard OCR
Umi-OCR --path /path/to/image.jpg            # OCR specified image
```

#### QR Code Operations

```
Umi-OCR --qrcode_create "text" "save_image.jpg"  # Create QR code
Umi-OCR --qrcode_read "image_to_recognize.jpg"   # Read QR code
```

#### Page Management

```
Umi-OCR --all_pages             # List all pages
Umi-OCR --add_page [index]      # Add page with template index
Umi-OCR --del_page [index]      # Delete page with index
```

#### Module Calls

```
Umi-OCR --all_modules                       # List available modules
Umi-OCR --call_py [module]                  # List Python module functions
Umi-OCR --call_qml [module]                 # List QML module functions
Umi-OCR --call_py [module] --func [func]    # Call Python function
Umi-OCR --call_qml [module] --func [func]   # Call QML function
```

#### Output Control

```
Umi-OCR --clip                  # Copy result to clipboard
Umi-OCR --output [file]         # Output to file (overwrite)
Umi-OCR --output_append [file]  # Output to file (append)
```

### Cross-Process Communication

The CLI implements a cross-process communication mechanism to handle commands when an instance of Umi-OCR is already running:

1. When Umi-OCR starts, it checks if another instance is already running
2. If an instance is running, it sends commands to the running instance via HTTP
3. The command is processed by the `/argv` endpoint in the HTTP server
4. Results are returned to the client

This ensures that only one instance of Umi-OCR runs at a time, while still allowing command-line control.

Sources: [UmiOCR-data/py_src/server/cmd_server.py:339-524](), [UmiOCR-data/py_src/server/cmd_client.py:102-136]()

## 3. HTTP API

The HTTP API allows external applications to integrate with Umi-OCR. It's implemented using the Bottle web framework in `web_server.py` with specific route handlers in `ocr_server.py` and `qrcode_server.py`.

### HTTP API Architecture

```mermaid
graph TD
    subgraph "HTTP Server Components"
        WebServer["WebServer\n(web_server.py)"]
        UmiWeb["UmiWeb\n(Bottle Application)"]
        WSGIRefServer["CustomWSGIServer\n(Server Implementation)"]
    end
    
    subgraph "API Endpoint Handlers"
        OCRServer["OCRServer\n(ocr_server.py)"]
        QRCodeServer["QRCodeServer\n(qrcode_server.py)"]
        DocServer["DocServer\n(doc_server.py)"]
        CMDHandler["Command Handler\n(/argv endpoint)"]
    end
    
    subgraph "Backend Integration"
        MissionOCR["MissionOCR"]
        MissionQRCode["MissionQRCode"]
        CmdServer["CmdServer"]
    end
    
    Client["External Client"] --> WebServer
    WebServer --> UmiWeb
    UmiWeb --> WSGIRefServer
    
    UmiWeb --> OCRServer
    UmiWeb --> QRCodeServer
    UmiWeb --> DocServer
    UmiWeb --> CMDHandler
    
    OCRServer --> MissionOCR
    QRCodeServer --> MissionQRCode
    CMDHandler --> CmdServer
```

Sources: [UmiOCR-data/py_src/server/web_server.py](), [UmiOCR-data/py_src/server/ocr_server.py](), [UmiOCR-data/py_src/server/qrcode_server.py]()

### API Endpoints

The HTTP API provides the following endpoints:

#### OCR Endpoints

1. **Get OCR Options**
   - Endpoint: `/api/ocr/get_options`
   - Method: `GET`
   - Response: JSON object containing available OCR configuration options
   - Source: [UmiOCR-data/py_src/server/ocr_server.py:83-87]()

2. **Perform OCR on Image**
   - Endpoint: `/api/ocr`
   - Method: `POST`
   - Request Body:
     ```json
     {
       "base64": "base64-encoded-image-data",
       "options": {
         "ocr.angle": false,
         "ocr.language": "简体中文",
         "ocr.maxSideLen": 1024,
         "tbpu.parser": "multi_para",
         "data.format": "text"
       }
     }
     ```
   - Response: JSON object with OCR results
   - Source: [UmiOCR-data/py_src/server/ocr_server.py:96-128]()

#### QR Code Endpoints

1. **QR Code Operations**
   - Endpoint: `/api/qrcode`
   - Method: `POST`
   - For scanning QR code, request body:
     ```json
     {
       "base64": "base64-encoded-image-data"
     }
     ```
   - For generating QR code, request body:
     ```json
     {
       "text": "text-to-encode",
       "options": {
         "format": "QRCode",
         "w": 256,
         "h": 256,
         "quiet_zone": -1,
         "ec_level": -1
       }
     }
     ```
   - Response: JSON object with result
   - Source: [UmiOCR-data/py_src/server/qrcode_server.py:42-55]()

#### Command Endpoint

1. **Command Processing**
   - Endpoint: `/argv`
   - Method: `POST`
   - Request Body: JSON array of command-line arguments
   - Response: Result of command execution as plain text
   - Note: This endpoint only accepts connections from localhost (127.0.0.1) for security reasons
   - Source: [UmiOCR-data/py_src/server/web_server.py:52-61]()

### Response Format

The OCR and QR code endpoints return JSON responses with a consistent format:

```json
{
  "code": 100,  // Status code: 100=success, 101=no text, others indicate errors
  "data": [...] // Results or error message
}
```

For OCR operations, the `data` field can contain either:
- A list of text blocks with position and content information when `data.format` is set to `"dict"`
- Plain text when `data.format` is set to `"text"`

Sources: [UmiOCR-data/py_src/server/ocr_server.py:123-128](), [UmiOCR-data/py_src/server/qrcode_server.py:101-126]()

### Server Implementation

The HTTP server uses a custom WSGI server implementation based on Python's `wsgiref.simple_server`. Key features include:

1. **Port Management**:
   - The server attempts to bind to a port starting from a configured value
   - If a port is already in use, it tries the next port until it finds an available one

2. **Connection Tracking**:
   - The server keeps track of active connections
   - When shutting down, it closes all active connections gracefully

3. **Cross-Origin Support**:
   - The API includes CORS headers to allow cross-origin requests

Sources: [UmiOCR-data/py_src/server/web_server.py:68-137]()

## Interface Integration

All three user interfaces interact with the same core systems, primarily the Mission Management System, which handles OCR tasks. This architecture ensures consistency across interfaces while allowing flexibility in how users interact with the application.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Interface\n(Qt/QML)"]
        CLI["Command Line Interface\n(cmd_server.py)"]
        HTTP["HTTP API\n(web_server.py)"]
    end
    
    subgraph "Core Systems"
        Mission["Mission Management\n(mission_ocr.py)"]
        QRMission["QR Code Missions\n(mission_qrcode.py)"]
        Config["Configuration System"]
    end
    
    GUI --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    GUI --> QRMission
    CLI --> QRMission
    HTTP --> QRMission
    
    GUI --"getValueDict()"--> Config
    CLI --"getValue()"--> Config
    HTTP --"get_options()"--> Config
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:37-38](), [UmiOCR-data/py_src/server/cmd_server.py:197-204](), [UmiOCR-data/py_src/server/ocr_server.py:113-118]()

Each interface accesses the same functionality but presents it in a different way suitable for different use cases:

- **GUI**: Interactive desktop usage with visual feedback
- **CLI**: Automation and scripting for batch processing
- **HTTP API**: Integration with other applications and services

This unified approach ensures that improvements to the core OCR functionality are automatically available across all interfaces.

---

# Page: GUI Components

# GUI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/qt_res/images/icons/split_view.svg](UmiOCR-data/qt_res/images/icons/split_view.svg)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml)
- [UmiOCR-data/qt_res/qml/Widgets/Button_.qml](UmiOCR-data/qt_res/qml/Widgets/Button_.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml](UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DoubleColumnLayout.qml](UmiOCR-data/qt_res/qml/Widgets/DoubleColumnLayout.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DoubleRowLayout.qml](UmiOCR-data/qt_res/qml/Widgets/DoubleRowLayout.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DoubleSwitchableLayout.qml](UmiOCR-data/qt_res/qml/Widgets/DoubleSwitchableLayout.qml)
- [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml](UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml)
- [UmiOCR-data/qt_res/qml/Widgets/Menu_.qml](UmiOCR-data/qt_res/qml/Widgets/Menu_.qml)
- [UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultTextContainer.qml](UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultTextContainer.qml)
- [UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultsTableView.qml](UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultsTableView.qml)
- [UmiOCR-data/qt_res/qml/Widgets/ToolTip_.qml](UmiOCR-data/qt_res/qml/Widgets/ToolTip_.qml)

</details>



This document describes the Qt/QML-based graphical user interface components used in Umi-OCR. It covers the structure, organization, and interaction patterns of the GUI components. For information about the core backend systems that these components interact with, see [Architecture](#2).

## Table of Contents
1. [Overview of GUI Architecture](#overview-of-gui-architecture)
2. [Core Layout Components](#core-layout-components)
3. [TabPages](#tabpages)
4. [Result Display Components](#result-display-components)
5. [File Handling Components](#file-handling-components)
6. [Reusable Widgets](#reusable-widgets)
7. [Component Interaction Patterns](#component-interaction-patterns)

## Overview of GUI Architecture

The Umi-OCR GUI is built using Qt Quick (QML) technology and follows a modular component-based architecture. The UI consists of various tab pages for different OCR functionalities, each built from reusable components and custom layouts.

```mermaid
graph TD
    subgraph "GUI Structure"
        MainWindow["MainWindow"]
        TabSystem["TabSystem"]
        TabPages["TabPages"]
        Widgets["Widgets"]
        Layouts["Layouts"]
        Results["Result Components"]
    end
    
    MainWindow --> TabSystem
    TabSystem --> TabPages
    
    TabPages --> Widgets
    TabPages --> Layouts
    TabPages --> Results
    
    subgraph "Tab Pages"
        ScreenshotOCR["ScreenshotOCR"]
        BatchOCR["BatchOCR"]
        QRCodePage["QRCode"]
    end
    
    TabPages --> ScreenshotOCR
    TabPages --> BatchOCR
    TabPages --> QRCodePage
    
    subgraph "Reusable Widgets"
        Buttons["Buttons"]
        ImageViewer["ImageViewer"]
        Tables["TableViews"]
        ConfigPanels["ConfigPanels"]
    end
    
    Widgets --> Buttons
    Widgets --> ImageViewer
    Widgets --> Tables
    Widgets --> ConfigPanels
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml]()

## Core Layout Components

### DoubleSwitchableLayout

A flexible layout component that allows users to switch between horizontal (row) and vertical (column) orientations. This component serves as the foundation for the main UI layout in all tab pages.

```mermaid
graph TD
    subgraph "DoubleSwitchableLayout Component"
        DSL["DoubleSwitchableLayout"]
        DRL["DoubleRowLayout<br>(Left-Right)"]
        DCL["DoubleColumnLayout<br>(Top-Bottom)"]
        ItemA["itemA<br>(First Component)"]
        ItemB["itemB<br>(Second Component)"]
        SplitBtn["Split View Button"]
    end
    
    DSL -- "isRow = true" --> DRL
    DSL -- "isRow = false" --> DCL
    DRL --> ItemA
    DRL --> ItemB
    DCL --> ItemA
    DCL --> ItemB
    DSL --> SplitBtn
    SplitBtn -- "toggles" --> DSL
```

Key properties and features:
- `itemA` and `itemB`: The two main content items to be displayed
- `isRow`: Boolean to control layout orientation (horizontal or vertical)
- `saveKey`: String identifier for saving layout state in application settings
- `hideAB`: Tracks which panel is hidden (0 = none, 1 = first panel, 2 = second panel)

The layout includes splitter controls that allow users to:
- Adjust the size ratio between panels
- Hide either panel
- Switch between row and column orientations
- Reset to default layout

Sources: [UmiOCR-data/qt_res/qml/Widgets/DoubleSwitchableLayout.qml](), [UmiOCR-data/qt_res/qml/Widgets/DoubleRowLayout.qml](), [UmiOCR-data/qt_res/qml/Widgets/DoubleColumnLayout.qml]()

## TabPages

The TabPages represent different functional areas of the application. Each inherits from a base `TabPage` class and implements specific OCR functionality.

### ScreenshotOCR

The Screenshot OCR tab allows users to capture a screenshot and perform OCR on it.

```mermaid
graph TD
    subgraph "ScreenshotOCR"
        SC["ScreenshotOCR.qml"]
        CS["ConfigsComp"]
        DL["DoubleSwitchableLayout"]
        PanelA["Panel A:<br>Image Display"]
        PanelB["Panel B:<br>Results & Settings"]
        IT["ImageWithText"]
        TBP["TabPanel"]
        RT["ResultsTableView"]
        Control["Control Buttons"]
    end
    
    SC --> CS
    SC --> DL
    DL --> PanelA
    DL --> PanelB
    PanelA --> IT
    PanelA --> Control
    PanelB --> TBP
    TBP --> RT
    TBP --> CS
```

Key functionality:
- Taking screenshots (`screenshot()`, `reScreenshot()`)
- Pasting images from clipboard (`paste()`)
- Processing images for OCR (`ocrImgID()`, `ocrPaths()`)
- Displaying OCR results (`onOcrGet()`, `showSimple()`)
- Managing mission state (`setMsnState()`)

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:11-144]()

### BatchOCR

Provides functionality for processing multiple images in sequence.

```mermaid
graph TD
    subgraph "BatchOCR"
        BC["BatchOCR.qml"]
        CS["ConfigsComp"]
        DL["DoubleSwitchableLayout"]
        PanelA["Panel A:<br>Files & Controls"]
        PanelB["Panel B:<br>Results & Settings"]
        FT["FilesTableView"]
        MC["MissionCtrlPanel"]
        TBP["TabPanel"]
        RT["ResultsTableView"]
        IA["IgnoreArea"]
    end
    
    BC --> CS
    BC --> DL
    DL --> PanelA
    DL --> PanelB
    PanelA --> FT
    PanelA --> MC
    PanelB --> TBP
    TBP --> RT
    TBP --> CS
    BC --> IA
```

Key functionality:
- Adding multiple image files (`addImages()`)
- Managing OCR tasks (`ocrStart()`, `ocrStop()`)
- Processing OCR results (`onOcrGet()`, `onOcrEnd()`)
- Previewing images and results (`msnPreview()`, `onPreview()`)

Sources: [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml:13-312]()

### QRCode

Tab for scanning QR codes from images and generating QR codes from text.

```mermaid
graph TD
    subgraph "QRCode"
        QC["QRCode.qml"]
        CS["QRCodeConfigs"]
        DL["DoubleSwitchableLayout"]
        PanelA["Panel A:<br>Image Display"]
        PanelB["Panel B:<br>Results/Settings/Generator"]
        IT["ImageWithText"]
        TBP["TabPanel"]
        RT["ResultsTableView"]
        WP["Write Panel"]
    end
    
    QC --> CS
    QC --> DL
    DL --> PanelA
    DL --> PanelB
    PanelA --> IT
    PanelB --> TBP
    TBP --> RT
    TBP --> CS
    TBP --> WP
```

Key functionality:
- Scanning QR codes from images (`scanImgID()`, `scanPaths()`)
- Generating QR codes from text (`writeBarcode()`, `reWriteBarcode()`)
- Displaying results (`onQRCodeGet()`, `showSimple()`)

Sources: [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml:12-464](), [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml:8-181]()

## Result Display Components

### ResultsTableView

A component for displaying OCR results with text selection, copying, and management features.

```mermaid
graph TD
    subgraph "ResultsTableView Components"
        RTV["ResultsTableView"]
        RM["ResultsModel"]
        TV["TableView"]
        RTC["ResultTextContainer"]
        CtrlBar["Control Bar"]
        MA["MouseArea"]
        SB["ScrollBar"]
        CM["Context Menu"]
    end
    
    RTV --> RM
    RTV --> TV
    RTV --> MA
    RTV --> SB
    RTV --> CtrlBar
    TV --> RTC
    MA --> CM
```

Key functionality:
- Adding OCR results (`addOcrResult()`)
- Managing text selection across multiple result containers (`selectIndex()`, `selectSingle()`, `selectAll()`)
- Copying selected text (`selectCopy()`, `selectAllCopy()`)
- Deleting results (`selectDel()`, `selectAllDel()`)
- Auto-scrolling to bottom (`toBottom()`)

Sources: [UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultsTableView.qml:9-530](), [UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultTextContainer.qml:10-176]()

### ResultTextContainer

Individual text container for displaying OCR results with selection and editing capabilities.

Key features:
- Displays OCR result metadata (title, timestamp, status)
- Provides text editing capabilities
- Supports text selection and keyboard shortcuts
- Handles focus and cursor positioning

Sources: [UmiOCR-data/qt_res/qml/Widgets/ResultLayout/ResultTextContainer.qml:10-176]()

## File Handling Components

### FilesTableView

A component for displaying and managing lists of files for batch processing.

```mermaid
graph TD
    subgraph "FilesTableView Components"
        FTV["FilesTableView"]
        HM["HeaderModel"]
        DM["DataModel"]
        THC["Table Header Container"]
        TV["TableView"]
        TP["Top Panel"]
        FD["FileDialog"]
    end
    
    FTV --> HM
    FTV --> DM
    FTV --> TP
    FTV --> THC
    FTV --> TV
    FTV --> FD
```

Key functionality:
- Adding files (`add()`)
- Removing files (`del()`, `clear()`)
- Updating file information (`set()`, `setProperty()`)
- Retrieving file data (`get()`, `getColumnsValue()`)
- File selection dialog integration

The component supports:
- Multiple columns with customizable headers
- File drag and drop
- File selection via dialog
- Display of file status and processing time

Sources: [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml:10-429]()

## Reusable Widgets

### Button_

A standard button component with consistent styling and tooltip support.

Features:
- Customizable text, colors, and borders
- Tooltip support
- Hover and press states

Sources: [UmiOCR-data/qt_res/qml/Widgets/Button_.qml:8-76]()

### DefaultTips

A simple component for displaying default/placeholder messages.

Sources: [UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml:8-28]()

### ToolTip_

A customized tooltip component for displaying hints on hover.

Sources: [UmiOCR-data/qt_res/qml/Widgets/ToolTip_.qml:9-37]()

### Menu_

A context menu component with customizable menu items.

Sources: [UmiOCR-data/qt_res/qml/Widgets/Menu_.qml:9-52]()

## Component Interaction Patterns

The GUI components interact through several established patterns:

### Python-QML Bridge

```mermaid
sequenceDiagram
    participant QML as "QML GUI Components"
    participant Bridge as "Python-QML Bridge"
    participant Python as "Python Backend"
    
    QML->>Bridge: "callPy(methodName, params)"
    Bridge->>Python: Execute python method
    Python-->>Bridge: Return result
    Bridge-->>QML: Python calls QML function
    
    note over QML,Python: Example: OCR Process
    QML->>Bridge: callPy("ocrImgID", clipID, configDict)
    Bridge->>Python: Process OCR request
    Python-->>Bridge: OCR result ready
    Bridge-->>QML: Call onOcrGet(res, imgID)
```

### Event Subscription System

The GUI uses a publish-subscribe pattern for event handling:

```mermaid
sequenceDiagram
    participant Component as "UI Component"
    participant PubSub as "PubSub System"
    participant Handlers as "Event Handlers"
    
    Component->>PubSub: subscribeGroup(eventName, target, method, key)
    note over Component,PubSub: Subscribe to events
    
    Handlers->>PubSub: Publish event
    PubSub->>Component: Call target method
    
    note over Component,PubSub: Unsubscribe when done
    Component->>PubSub: unsubscribeGroup(key)
```

Example from ScreenshotOCR:
```javascript
// Subscribe to events
qmlapp.pubSub.subscribeGroup("<<screenshot>>", this, "screenshot", ctrlKey)

// Unsubscribe from events
qmlapp.pubSub.unsubscribeGroup(ctrlKey)
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:147-160]()

### Configuration Management

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Config as "Config Component"
    participant System as "Config System"
    
    UI->>Config: getValue(key)
    Config->>System: Retrieve configuration
    System-->>Config: Return value
    Config-->>UI: Return to component
    
    UI->>Config: getValueDict()
    Config-->>UI: Return full config dictionary
```

Example:
```javascript
// Get a single configuration value
const popMainWindow = configsComp.getValue("action.popMainWindow")

// Get entire configuration dictionary for backend
const configDict = configsComp.getValueDict()
tabPage.callPy("ocrImgID", clipID, configDict)
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:37-38](), [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:134-139]()

This documentation covers the main GUI components of Umi-OCR, their organization, and interaction patterns. These components provide a modular, reusable framework for the various OCR functionalities offered by the application.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [UmiOCR-data/py_src/server/cmd_client.py](UmiOCR-data/py_src/server/cmd_client.py)
- [UmiOCR-data/py_src/server/cmd_server.py](UmiOCR-data/py_src/server/cmd_server.py)
- [docs/README_CLI.md](docs/README_CLI.md)
- [docs/http/api_doc.md](docs/http/api_doc.md)

</details>



The Command Line Interface (CLI) system in Umi-OCR enables users to control the application, perform OCR operations, manage UIs, and integrate with other applications from the command line without requiring GUI interaction. This allows for scripting, automation, and flexible workflows in both interactive and batch processing scenarios.

For the HTTP API that works alongside the CLI system, see [HTTP API](#3.3).

## Architecture Overview

```mermaid
graph TD
    User["User Command"] --> CmdClient["Command Client<br>(cmd_client.py)"]
    CmdClient --> IsRunning{"Is Umi-OCR<br>running?"}
    IsRunning -- "Yes" --> SendCmd["Send Command<br>via HTTP"]
    IsRunning -- "No" --> StartNew["Start New<br>Umi-OCR Process"]
    StartNew --> SendCmd
    SendCmd --> HTTPServer["HTTP Server<br>(/argv endpoint)"]
    HTTPServer --> CmdServer["Command Server<br>(cmd_server.py)"]
    CmdServer --> CmdParser["Command Parser<br>(argparse)"]
    CmdParser --> CmdExecutor["Command Executor<br>(execute())"]
    CmdExecutor --> CmdActuator["Command Actuator<br>(CmdActuator)"]
    
    CmdActuator --> WindowControl["Window Control<br>(ctrlWindow())"]
    CmdActuator --> OCROperations["OCR Operations<br>(quick_ocr())"]
    CmdActuator --> QRCodeOperations["QR Code Operations<br>(qrcode_read/create())"]
    CmdActuator --> PageManagement["Page Management<br>(addPage/delPage())"]
    CmdActuator --> ModuleFunctionCall["Module Function Call<br>(call())"]
```

Sources: [UmiOCR-data/py_src/server/cmd_client.py](), [UmiOCR-data/py_src/server/cmd_server.py]()

The CLI system consists of two main components:

1. **Command Client** (`cmd_client.py`): Handles the initial command processing, determines if Umi-OCR is already running, and either sends commands to the running instance via HTTP or starts a new instance.

2. **Command Server** (`cmd_server.py`): Processes incoming commands within the Umi-OCR process, parses them using `argparse`, and executes them through the Command Actuator.

## Command Execution Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CmdClient as "cmd_client.py"
    participant HTTPServer as "HTTP Server"
    participant CmdServer as "cmd_server.py"
    participant CmdActuator as "CmdActuator"
    participant System as "Umi-OCR System"

    User->>CmdClient: Execute command<br>(umi-ocr --screenshot)
    CmdClient->>CmdClient: Check if Umi-OCR is running<br>(_isMultiOpen())
    
    alt Umi-OCR is running
        CmdClient->>HTTPServer: Send command via HTTP<br>(_sendCmd())
    else Umi-OCR is not running
        CmdClient->>CmdClient: Start new Umi-OCR process<br>(_newSend())
        CmdClient->>HTTPServer: Send command via HTTP
    end
    
    HTTPServer->>CmdServer: Pass command to<br>CmdServer.execute()
    CmdServer->>CmdServer: Parse command<br>(CmdServer.parse())
    
    alt Command is --screenshot
        CmdServer->>CmdActuator: Execute screenshot OCR<br>(quick_ocr())
        CmdActuator->>System: Perform screenshot OCR
    else Command is --qrcode_read
        CmdServer->>CmdActuator: Execute QR code reading<br>(qrcode_read())
        CmdActuator->>System: Perform QR code reading
    else Command is --all_pages
        CmdServer->>CmdActuator: List all pages<br>(getAllPages())
        CmdActuator->>System: Get page information
    else Command is --call_qml/--call_py
        CmdServer->>CmdActuator: Call module function<br>(call())
        CmdActuator->>System: Execute function
    end
    
    System->>CmdActuator: Return result
    CmdActuator->>CmdServer: Return result
    CmdServer->>HTTPServer: Return result
    HTTPServer->>CmdClient: Return result
    
    CmdClient->>CmdClient: Process output options<br>(--clip, --output, etc.)
    CmdClient->>User: Display result
```

Sources: [UmiOCR-data/py_src/server/cmd_client.py:104-136](), [UmiOCR-data/py_src/server/cmd_server.py:454-474]()

When a user executes a command:

1. `cmd_client.py` checks if Umi-OCR is already running by examining process IDs
2. If running, it sends the command via HTTP; otherwise, it starts a new instance
3. The HTTP server passes the command to `CmdServer.execute()`
4. The command is parsed and executed by the appropriate method in `CmdActuator`
5. Results are returned through the same channel and processed according to output options

## Command Categories and Usage

### Application Control Commands

| Command | Description |
|---------|-------------|
| `--show` | Make the app appear in the foreground |
| `--hide` | Hide app in the background |
| `--quit` | Quit the application |
| `--reload` | Reload settings from the configuration file |

Sources: [UmiOCR-data/py_src/server/cmd_server.py:187-196](), [docs/README_CLI.md:22-30]()

### OCR Commands

| Command | Description | Example |
|---------|-------------|---------|
| `--screenshot` | Screenshot OCR | `umi-ocr --screenshot` |
| `--clipboard` | Clipboard OCR | `umi-ocr --clipboard` |
| `--path` | Path OCR | `umi-ocr --path "image.png" "folder"` |

Sources: [UmiOCR-data/py_src/server/cmd_server.py:198-270](), [docs/README_CLI.md:32-84]()

#### Automated Screenshot Options

For `--screenshot`, you can specify screen and region parameters:

```bash
umi-ocr --screenshot screen=0 rect=0,100,500,200
```

- `screen`: Display monitor index (starting from 0)
- `rect`: Region as x,y,width,height coordinates

Sources: [UmiOCR-data/py_src/server/cmd_server.py:227-241](), [docs/README_CLI.md:36-72]()

### QR Code Commands

| Command | Description | Example |
|---------|-------------|---------|
| `--qrcode_read` | Read QR codes from images | `umi-ocr --qrcode_read "qrcode.png"` |
| `--qrcode_create` | Create a QR code from text | `umi-ocr --qrcode_create "Hello" "output.png" 128` |

Sources: [UmiOCR-data/py_src/server/cmd_server.py:272-334](), [docs/README_CLI.md:92-102]()

### Output Control Commands

| Command | Description | Example |
|---------|-------------|---------|
| `--clip` | Copy results to clipboard | `umi-ocr --screenshot --clip` |
| `--output` | Save results to file (overwrite) | `umi-ocr --screenshot --output "result.txt"` |
| `--output_append` | Save results to file (append) | `umi-ocr --screenshot --output_append "results.txt"` |
| `-->` | Equivalent to `--output` | `umi-ocr --screenshot --> "result.txt"` |
| `-->>` | Equivalent to `--output_append` | `umi-ocr --screenshot -->> "results.txt"` |

Sources: [UmiOCR-data/py_src/server/cmd_client.py:44-101](), [docs/README_CLI.md:113-127]()

### Advanced Commands

| Command | Description | Example |
|---------|-------------|---------|
| `--all_pages` | List all page templates and open pages | `umi-ocr --all_pages` |
| `--add_page [index]` | Add a new page | `umi-ocr --add_page 2` |
| `--del_page [index]` | Delete an existing page | `umi-ocr --del_page 1` |
| `--all_modules` | List all available modules | `umi-ocr --all_modules` |
| `--call_py [module]` | List/call Python module functions | `umi-ocr --call_py MissionOCR` |
| `--call_qml [module]` | List/call QML module functions | `umi-ocr --call_qml BatchOCR` |
| `--func [function]` | Specify function to call | `umi-ocr --call_qml BatchOCR --func addImagePaths` |
| `--thread` | Execute function in child thread | `umi-ocr --call_qml BatchOCR --func addImagePaths --thread` |

Sources: [UmiOCR-data/py_src/server/cmd_server.py:30-183](), [docs/README_CLI.md:134-212]()

## Integration with HTTP API

The CLI system uses HTTP for cross-process communication, with the `/argv` endpoint handling command requests.

```mermaid
graph LR
    CmdClient["Client<br>(cmd_client.py)"] -- "POST JSON array<br>['--screenshot', '--clip']" --> HTTPEndpoint["/argv Endpoint"]
    HTTPEndpoint --> CmdServer["Server<br>(cmd_server.py)"]
    CmdServer --> Command["Command Processing"]
    Command --> Result["JSON Response"]
    Result --> CmdClient
```

Sources: [UmiOCR-data/py_src/server/cmd_client.py:104-136](), [docs/README_CLI.md:10-17]()

Benefits of this architecture:
1. Control Umi-OCR without starting new processes
2. Enable automation with other tools
3. Provide consistent interface between CLI and HTTP API
4. Support for cross-language integration

## Command Implementation Details

### Command Client Implementation

The `cmd_client.py` file handles:

1. Process checking through `_isMultiOpen()` function 
2. HTTP command sending through `_sendCmd()` function
3. Process starting through `_newSend()` function 
4. Output handling (file/clipboard) through `_output()` and `_clip()` functions

Sources: [UmiOCR-data/py_src/server/cmd_client.py:16-184]()

### Command Server Implementation

The `cmd_server.py` file contains:

1. Command Parser (`CmdServer.init()`) - Sets up command-line arguments using `argparse`
2. Command Executor (`CmdServer.execute()`) - Routes commands to appropriate handlers
3. Command Actuator (`CmdActuator`) - Contains methods implementing each command type

```mermaid
classDiagram
    class _Cmd {
        -_parser
        +init()
        +parse(argv)
        +execute(argv)
        +format_paras(paras)
    }
    
    class _Actuator {
        -pyDict
        -qmlDict
        -tagPageConn
        +initCollect(qmlModuleDict)
        +getAllPages()
        +addPage(index)
        +delPage(index)
        +addPageByKey(key)
        +getModules()
        +getModuleFromName(moduleName, type_)
        +getModulesHelp()
        +getModuleFuncsHelp(moduleName, type_)
        +call(moduleName, type_, funcName, thread, *paras)
        +ctrlWindow(show, hide, quit)
        +quick_ocr(ss, clip, paras)
        +qrcode_create(paras)
        +qrcode_read(paras)
    }
    
    _Cmd --> _Actuator : uses
```

Sources: [UmiOCR-data/py_src/server/cmd_server.py:15-337](), [UmiOCR-data/py_src/server/cmd_server.py:341-524]()

## Command Simplification Features

The CLI supports two types of command simplification:

1. **Shorthand Commands**: First few letters of a command can be used instead of the full command
   ```bash
   # These are equivalent
   umi-ocr --screenshot
   umi-ocr --sc
   ```

2. **Executable Name**: Lowercase `umi-ocr` can be used instead of `Umi-OCR.exe`

Sources: [docs/README_CLI.md:104-108]()

## Examples and Use Cases

### Basic Usage

```bash
# Screenshot OCR
umi-ocr --screenshot

# Clipboard OCR
umi-ocr --clipboard

# Path OCR with multiple files/folders
umi-ocr --path "image1.png" "image2.jpg" "folder"

# Create QR code with size 128x128
umi-ocr --qrcode_create "Hello, world!" "qrcode.png" 128

# Read QR code
umi-ocr --qrcode_read "qrcode.png"
```

### Output Control

```bash
# Copy result to clipboard
umi-ocr --screenshot --clip

# Save result to file
umi-ocr --screenshot --output "result.txt"

# Append result to file
umi-ocr --screenshot --output_append "results.txt"

# Using shorthand notation
umi-ocr --screenshot --> "result.txt"
umi-ocr --screenshot -->> "results.txt"
```

### Complex Workflow Example

```bash
# 1. Check all available page templates
umi-ocr --all_pages

# 2. Create a "Batch OCR" page (assuming index 2)
umi-ocr --add_page 2

# 3. Check available modules and find BatchOCR
umi-ocr --all_modules

# 4. Add multiple image paths to the batch
umi-ocr --call_qml BatchOCR --func addImagePaths '[\"C:/path1.png\", \"C:/path2.jpg\"]'

# 5. Start the batch OCR process
umi-ocr --call_qml BatchOCR --func startOcr
```

Sources: [docs/README_CLI.md:219-256]()

## Limitations

1. **Output Redirection**: Standard system redirection (`>` or `|`) may not work reliably due to runtime environment limitations. Use the built-in output options (`--output`, `--clip`) instead.

2. **Cross-Platform Support**: Some features like clipboard operations have limited functionality on non-Windows platforms.

3. **HTTP Dependency**: CLI requires the HTTP server to be enabled in Umi-OCR settings.

Sources: [docs/README_CLI.md:129-130](), [docs/http/argv.md]()

## Conclusion

The Command Line Interface provides a powerful way to control Umi-OCR programmatically. By combining the various commands, complex workflows can be automated and integrated with other tools. The HTTP-based architecture ensures that commands can be sent to a running instance of Umi-OCR, making it efficient for scripting and automation scenarios.

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [UmiOCR-data/py_src/mission/mission_qrcode.py](UmiOCR-data/py_src/mission/mission_qrcode.py)
- [UmiOCR-data/py_src/server/ocr_server.py](UmiOCR-data/py_src/server/ocr_server.py)
- [UmiOCR-data/py_src/server/qrcode_server.py](UmiOCR-data/py_src/server/qrcode_server.py)
- [UmiOCR-data/py_src/server/web_server.py](UmiOCR-data/py_src/server/web_server.py)
- [docs/README_CLI.md](docs/README_CLI.md)
- [docs/http/api_doc.md](docs/http/api_doc.md)

</details>



The HTTP API provides a RESTful interface for integrating Umi-OCR's optical character recognition capabilities with other applications or services. This page documents the API endpoints, request/response formats, and usage patterns for accessing OCR, document processing, and QR code functionality programmatically.

The HTTP API enables third-party applications to utilize Umi-OCR as a service without directly interacting with the GUI. For information about the command-line interface, see [Command Line Interface](#3.2).

## HTTP Server Architecture

The Umi-OCR HTTP server is built on the Bottle web framework and runs on localhost by default. It provides endpoints for OCR, document processing, QR code reading/generation, and command-line integration.

```mermaid
graph TD
    subgraph "Client Applications"
        WebApp["Web Application"]
        Script["Script"]
        ExternalApp["External Application"]
    end
    
    subgraph "Umi-OCR HTTP Server"
        WebServer["web_server.py\nWSGIRefServer"]
        OCRServer["ocr_server.py"]
        QRServer["qrcode_server.py"]
        DocServer["doc_server.py"]
        CmdServer["cmd_server.py"]
    end
    
    subgraph "Mission System"
        MissionManager["Mission Manager"]
        MissionOCR["MissionOCR"]
        MissionQRCode["MissionQRCode"]
        MissionDOC["MissionDOC"]
    end
    
    WebApp -->|"HTTP Requests"| WebServer
    Script -->|"HTTP Requests"| WebServer
    ExternalApp -->|"HTTP Requests"| WebServer
    
    WebServer --> OCRServer
    WebServer --> QRServer
    WebServer --> DocServer
    WebServer --> CmdServer
    
    OCRServer --> MissionOCR
    QRServer --> MissionQRCode
    DocServer --> MissionDOC
    
    MissionOCR --> MissionManager
    MissionQRCode --> MissionManager
    MissionDOC --> MissionManager
```

Sources: [UmiOCR-data/py_src/server/web_server.py:1-164](), [UmiOCR-data/py_src/server/ocr_server.py:1-177](), [UmiOCR-data/py_src/server/qrcode_server.py:1-128]()

## API Endpoints Overview

The HTTP API exposes several endpoints for different functionalities:

```mermaid
graph LR
    Root["/"]
    
    subgraph "Image OCR API"
        OCROptions["/api/ocr/get_options"]
        OCRProcess["/api/ocr"]
    end
    
    subgraph "QR Code API"
        QRCodeProcess["/api/qrcode"]
    end
    
    subgraph "Document OCR API"
        DocOptions["/api/doc/get_options"]
        DocUpload["/api/doc/upload"]
        DocResult["/api/doc/result"]
        DocDownload["/api/doc/download"]
        DocFile["/api/doc/download/:id"]
        DocClear["/api/doc/clear/:id"]
    end
    
    subgraph "Command Line API"
        CmdArgv["/argv"]
    end
    
    Root --> OCROptions
    Root --> OCRProcess
    Root --> QRCodeProcess
    Root --> DocOptions
    Root --> DocUpload
    Root --> DocResult
    Root --> DocDownload
    Root --> DocFile
    Root --> DocClear
    Root --> CmdArgv
```

Sources: [UmiOCR-data/py_src/server/web_server.py:40-66](), [docs/http/api_doc.md:1-451]()

## Server Configuration

Before using the HTTP API, you need to ensure the HTTP server is enabled and properly configured in the Umi-OCR application settings.

By default, the server runs on `127.0.0.1` (localhost) and automatically selects an available port starting from the configured port number. The server only accepts connections from the local machine for security purposes.

The server configuration is handled in `web_server.py`, which instantiates a custom `WSGIRefServer` class to manage HTTP requests. The server runs in a separate thread using Qt's `QThreadPool`.

Sources: [UmiOCR-data/py_src/server/web_server.py:68-137](), [UmiOCR-data/py_src/server/web_server.py:139-164]()

## Image OCR API

The image OCR API provides endpoints for retrieving OCR configuration options and performing OCR on images.

### OCR Options Endpoint

```
GET /api/ocr/get_options
```

Returns a JSON object containing all available OCR configuration options, their descriptions, default values, and allowed values.

Example response (truncated):

```json
{
  "ocr.angle": {
    "title": "Auto rotate",
    "default": false,
    "type": "boolean"
  },
  "ocr.language": {
    "title": "Recognition language",
    "default": "简体中文",
    "optionsList": [
      ["简体中文", "Simplified Chinese"],
      ["English", "English"]
    ],
    "type": "enum"
  },
  "tbpu.parser": {
    "title": "Layout parsing scheme",
    "default": "multi_para",
    "optionsList": [
      ["multi_para", "Multi-column - paragraph break"],
      ["multi_line", "Multi-column - always break"],
      ["single_para", "Single-column - paragraph break"]
    ],
    "type": "enum"
  }
}
```

Sources: [UmiOCR-data/py_src/server/ocr_server.py:9-51](), [UmiOCR-data/py_src/server/ocr_server.py:83-87]()

### OCR Processing Endpoint

```
POST /api/ocr
```

Performs OCR on a base64-encoded image.

Request body:

```json
{
  "base64": "iVBORw0KGgoAAAANSUhEUgAA...", // Required: Base64-encoded image
  "options": {                           // Optional: OCR configuration options
    "ocr.angle": false,
    "ocr.language": "简体中文",
    "tbpu.parser": "multi_para",
    "data.format": "text"
  }
}
```

Response:

```json
{
  "code": 100,              // Status code (100 = success)
  "data": "Recognized text" // OCR result as text or dict based on data.format
}
```

The process flow for an OCR request is:

```mermaid
sequenceDiagram
    participant Client
    participant OCRServer as "ocr_server.py"
    participant MissionOCR
    participant TBPU as "Text Block Post-Processing"
    
    Client->>OCRServer: POST /api/ocr (base64 image)
    OCRServer->>OCRServer: Parse and validate request
    OCRServer->>OCRServer: Apply default options if needed
    OCRServer->>OCRServer: Check ignore area parameter
    OCRServer->>MissionOCR: addMissionWait(options, image)
    MissionOCR->>MissionOCR: Process image with OCR engine
    MissionOCR->>TBPU: Apply text layout parsing
    TBPU-->>MissionOCR: Return formatted text blocks
    MissionOCR-->>OCRServer: Return OCR results
    
    alt format=text
        OCRServer->>OCRServer: Convert results to plain text
    end
    
    OCRServer-->>Client: Return JSON response
```

Sources: [UmiOCR-data/py_src/server/ocr_server.py:54-128](), [UmiOCR-data/py_src/server/ocr_server.py:96-128]()

## QR Code API

The QR code API provides functionality for both reading QR codes from images and generating QR code images from text.

### QR Code Processing Endpoint

```
POST /api/qrcode
```

This endpoint serves two purposes based on the request parameters:

#### 1. Reading QR Codes

Request body:

```json
{
  "base64": "iVBORw0KGgoAAAANSUhEUgAA...", // Required: Base64-encoded image
  "options": {                           // Optional: QR code reading options
    "preprocessing.median_filter_size": 3,
    "preprocessing.contrast_factor": 1.5
  }
}
```

Response:

```json
{
  "code": 100,             // Status code (100 = success)
  "data": [                // Array of detected QR codes
    {
      "text": "Hello, world!",
      "format": "QRCode",
      "orientation": 0,
      "box": [[10, 10], [110, 10], [110, 110], [10, 110]]
    }
  ]
}
```

#### 2. Generating QR Codes

Request body:

```json
{
  "text": "Hello, world!",  // Required: Text to encode in QR code
  "options": {              // Optional: QR code generation options
    "format": "QRCode",     // QR code format
    "w": 256,               // Width in pixels
    "h": 256,               // Height in pixels
    "quiet_zone": 4,        // Quiet zone width
    "ec_level": 2           // Error correction level
  }
}
```

Response:

```json
{
  "code": 100,                         // Status code (100 = success)
  "data": "iVBORw0KGgoAAAANSUhEUgAA..." // Base64-encoded QR code image
}
```

Sources: [UmiOCR-data/py_src/server/qrcode_server.py:1-128](), [UmiOCR-data/py_src/mission/mission_qrcode.py:19-44]()

## Document OCR API

The document OCR API provides functionality for performing OCR on multi-page documents such as PDFs. This is a multi-step process that requires several API calls.

### Document OCR Workflow

The document OCR process involves 5 steps:

```mermaid
flowchart TD
    A["1. Query Parameters
    GET /api/doc/get_options"] -->
    B["2. Upload Document
    POST /api/doc/upload"] -->
    C["3. Check Task Status
    POST /api/doc/result"] -->
    D["4. Generate Output Files
    POST /api/doc/download"]
    D --> E["5. Download Files
    GET /api/doc/download/:id"]
    E --> F["6. Clean Up
    GET /api/doc/clear/:id"]
    
    C -->|"Not done"| C
```

1. **Query Parameters**: Retrieve available document OCR parameters and options.
2. **Upload Document**: Upload the document file and specify OCR options.
3. **Check Task Status**: Poll the task status until processing is complete.
4. **Generate Output Files**: Request generation of the output files in desired formats.
5. **Download Files**: Download the generated files.
6. **Clean Up**: Clean up the task resources.

For detailed information about each step, request/response formats, and parameters, refer to the [Document OCR API documentation](docs/http/api_doc.md).

Sources: [docs/http/api_doc.md:26-451]()

### Document OCR Parameters

The document OCR API supports numerous parameters to control the OCR process:

| Parameter | Description |
|-----------|-------------|
| `ocr.language` | OCR language/model |
| `ocr.cls` | Enable text direction correction |
| `ocr.limit_side_len` | Limit image side length for processing |
| `tbpu.parser` | Layout parsing scheme |
| `tbpu.ignoreArea` | Areas to ignore during OCR |
| `pageRangeStart` | Starting page for OCR |
| `pageRangeEnd` | Ending page for OCR |
| `pageList` | Specific pages to process |
| `password` | Document password if encrypted |
| `doc.extractionMode` | Content extraction mode |

Sources: [docs/http/api_doc.md:198-214]()

## Command Line Integration

The HTTP API also provides an endpoint for command-line integration:

```
POST /argv
```

This endpoint is used internally by the command-line interface to communicate with the Umi-OCR process. It only accepts requests from localhost (`127.0.0.1`) for security reasons.

Request body:

```json
{
  "argv": ["--screenshot", "--clip"]
}
```

The command-line interface converts command-line arguments into HTTP requests to this endpoint, allowing for cross-process communication and preventing multiple instances of Umi-OCR from running simultaneously.

Sources: [UmiOCR-data/py_src/server/web_server.py:51-61](), [docs/README_CLI.md:9-17]()

## Error Handling

The HTTP API uses a consistent error response format:

```json
{
  "code": 802,              // Error code
  "data": "Error message"   // Error description
}
```

Common error codes:

- `100`: Success
- `800-899`: Request parsing errors
- `900-999`: Server-side errors

Each API endpoint may also have specific error codes documented in their respective sections.

## Cross-Origin Resource Sharing (CORS)

The HTTP API supports Cross-Origin Resource Sharing (CORS), allowing web applications from different origins to access the API. This is implemented in the `web_server.py` file.

Sources: [UmiOCR-data/py_src/server/web_server.py:24-38]()

## Security Considerations

The HTTP API is designed to run on localhost only, which restricts access to applications running on the same machine. This is an intentional security measure to prevent unauthorized access from external networks.

If you need to access the API from remote machines, you would need to set up your own secure proxy server or VPN solution.

## Example Usage

### OCR on an Image

```javascript
// JavaScript example
const url = "http://127.0.0.1:1224/api/ocr";
const data = {
    "base64": "iVBORw0KGgoAAAANSUhEUgAA...", // Base64-encoded image
    "options": {
        "ocr.angle": false,
        "ocr.language": "简体中文",
        "tbpu.parser": "multi_para",
        "data.format": "text"
    }
};

fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
})
.then(response => response.json())
.then(result => console.log(result))
.catch(error => console.error(error));
```

### Reading QR Codes

```javascript
// JavaScript example
const url = "http://127.0.0.1:1224/api/qrcode";
const data = { "base64": "iVBORw0KGgoAAAANSUhEUgAA..." };

fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
})
.then(response => response.json())
.then(result => {
    if (result.code === 100) {
        console.log("QR content:", result.data[0].text);
    }
})
.catch(error => console.error(error));
```

Sources: [UmiOCR-data/py_src/server/ocr_server.py:131-176](), [UmiOCR-data/py_src/server/qrcode_server.py:58-127]()

## HTTP API vs CLI vs GUI

The Umi-OCR application provides three interfaces for accessing its functionality:

1. **GUI Interface**: Interactive graphical user interface for direct user operation
2. **Command Line Interface**: Terminal-based interface for scripting and automation
3. **HTTP API**: RESTful API for integration with other applications

The HTTP API serves as the foundation for both the GUI and CLI interfaces, with the CLI actually using the HTTP API internally for all operations.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Interface"]
        CLI["Command Line Interface"]
        HTTP["HTTP API Clients"]
    end
    
    subgraph "Communication Layer"
        HTTPServer["HTTP Server (Bottle)"]
    end
    
    subgraph "Core Processing"
        Mission["Mission System"]
        OCR["OCR Engine"]
        TextProc["Text Processing"]
    end
    
    GUI -->|"Direct QML/Python Calls"| Mission
    CLI -->|"HTTP Requests to /argv"| HTTPServer
    HTTP -->|"HTTP Requests"| HTTPServer
    
    HTTPServer --> Mission
    Mission --> OCR
    OCR --> TextProc
```

Sources: [UmiOCR-data/py_src/server/web_server.py:1-164](), [docs/README_CLI.md:9-17]()

---

# Page: OCR Features

# OCR Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/py_src/mission/mission.py](UmiOCR-data/py_src/mission/mission.py)
- [UmiOCR-data/py_src/mission/mission_ocr.py](UmiOCR-data/py_src/mission/mission_ocr.py)
- [UmiOCR-data/py_src/server/doc_server.py](UmiOCR-data/py_src/server/doc_server.py)
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py](UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py)
- [UmiOCR-data/py_src/utils/thread_pool.py](UmiOCR-data/py_src/utils/thread_pool.py)
- [UmiOCR-data/py_src/utils/utils.py](UmiOCR-data/py_src/utils/utils.py)

</details>



This page provides a comprehensive overview of the core OCR (Optical Character Recognition) functionality in Umi-OCR. It covers the main OCR modes, the processing pipeline, and key OCR capabilities. For specific implementation details of each OCR mode, see their respective dedicated pages ([Screenshot OCR](#4.1), [Batch OCR](#4.2), [Document OCR](#4.3), and [QR Code Processing](#4.4)).

## OCR System Architecture

Umi-OCR implements a mission-based architecture for OCR processing. This approach allows for efficient handling of various types of OCR requests with a unified processing pipeline.

### Mission System for OCR

The OCR functionality is built on a mission management system that handles task queuing, execution, and callback management.

```mermaid
classDiagram
    class Mission {
        -_msnInfoDict
        -_msnListDict
        -_msnPausedDict
        +addMissionList(msnInfo, msnList)
        +stopMissionList(msnIDs)
        +pauseMissionList(msnIDs)
        +resumeMissionList(msnIDs)
        +getMissionListsLength()
        +addMissionWait(argd, msnList)
        #msnPreTask(msnInfo)
        #msnTask(msnInfo, msn)
    }
    
    class MissionOCR {
        -_apiKey
        -_api
        +addMissionList(msnInfo, msnList)
        +msnPreTask(msnInfo)
        +msnTask(msnInfo, msn)
        +getStatus()
        +setApi(apiKey, info)
        -_dictShortKey(d)
        +getLocalOptions()
    }
    
    Mission <|-- MissionOCR
```

Sources: [UmiOCR-data/py_src/mission/mission.py](), [UmiOCR-data/py_src/mission/mission_ocr.py]()

The base `Mission` class provides core functionality for managing task queues, while `MissionOCR` extends it with OCR-specific capabilities. This design allows for:

- **Asynchronous processing**: OCR tasks run in the background without blocking the UI
- **Task management**: Tasks can be paused, resumed, or stopped
- **Prioritization**: Different task queues can be scheduled in sequential or round-robin modes
- **Status tracking**: Progress information is available for UI updates

### OCR Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        Screenshot["Screenshot"]
        ImageFiles["Image Files"]
        Documents["PDF/Documents"]
        QRCodes["QR Codes"]
    end
    
    subgraph "Mission Management"
        MissionCtrl["MissionOCR"]
        TaskQueue["Task Queue Management"]
    end
    
    subgraph "OCR Processing"
        OCREngine["OCR Engine API"]
        TBPU["Text Block Post-Processing"]
    end
    
    subgraph "Output Formats"
        TextOutput["Text"]
        CSV["CSV/Excel"]
        JSON["JSON/JSONL"]
        PDF["Searchable PDF"]
    end
    
    Screenshot --> MissionCtrl
    ImageFiles --> MissionCtrl
    Documents --> MissionCtrl
    QRCodes --> MissionCtrl
    
    MissionCtrl --> TaskQueue
    TaskQueue --> OCREngine
    OCREngine --> TBPU
    
    TBPU --> TextOutput
    TBPU --> CSV
    TBPU --> JSON
    TBPU --> PDF
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py](), [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py]()

This pipeline demonstrates how OCR requests flow through the system:

1. Input is collected from various sources
2. The mission controller queues tasks
3. Tasks are processed by the OCR engine
4. Text block post-processing organizes the results
5. Results are formatted for output

## OCR Modes

Umi-OCR provides four main OCR modes to handle different types of content recognition needs.

### Screenshot OCR

Screenshot OCR enables capturing screen content and extracting text from it.

```mermaid
flowchart TB
    subgraph "User Interaction"
        Hotkey["Hotkey Trigger"]
        Clipboard["Clipboard Paste"]
    end
    
    subgraph "ScreenshotOCR Class"
        ScreenOCR["ScreenshotOCR.py"]
        ocrImgID["ocrImgID()"]
        _msnImage["_msnImage()"]
    end
    
    subgraph "Processing"
        PixmapProvider["PixmapProvider"]
        MissionOCR["MissionOCR"]
        Callbacks["OCR Callbacks"]
    end
    
    Hotkey --> ScreenOCR
    Clipboard --> ScreenOCR
    
    ScreenOCR --> ocrImgID
    ocrImgID --> PixmapProvider
    PixmapProvider --> _msnImage
    _msnImage --> MissionOCR
    MissionOCR --> Callbacks
```

Sources: [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py]()

Key features:
- Hotkey activation for screen area selection
- Clipboard integration for pasting images
- Preview of captured content
- Interactive text selection from results
- Support for mathematical formula recognition

### Batch OCR

Batch OCR allows processing multiple image files in a single operation.

```mermaid
flowchart TB
    subgraph "Input"
        ImageFiles["Image Files (.jpg, .png, .bmp, etc.)"]
    end
    
    subgraph "Processing"
        MissionOCR["MissionOCR"]
        ConfigOptions["OCR Configuration"]
        IgnoreArea["Ignore Areas"]
    end
    
    subgraph "Output"
        TXT["TXT Files"]
        JSONL["JSONL Files"]
        MD["Markdown Files"]
        CSV["CSV (Excel) Files"]
    end
    
    ImageFiles --> MissionOCR
    ConfigOptions --> MissionOCR
    IgnoreArea --> MissionOCR
    
    MissionOCR --> TXT
    MissionOCR --> JSONL
    MissionOCR --> MD
    MissionOCR --> CSV
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py]()

Key features:
- Support for various image formats: JPG, PNG, WEBP, BMP, TIFF, etc.
- Multiple output formats: TXT, JSONL, MD, CSV (Excel)
- No limit on batch size
- Ability to exclude specific areas from recognition (ignore areas)
- Auto shutdown/sleep on completion

### Document OCR

Document OCR processes PDF and other document formats to extract text or create searchable documents.

```mermaid
flowchart TB
    subgraph "Input"
        PDF["PDF Files"]
        XPS["XPS Files"]
        EPUB["EPUB/MOBI/FB2/CBZ"]
    end
    
    subgraph "Processing"
        DocServer["doc_server.py"]
        MissionDOC["MissionDOC"]
        ExtractionModes["Extraction Modes:
        - Mixed OCR/Text
        - Full Page OCR
        - Image Only OCR
        - Text Only Copy"]
    end
    
    subgraph "Output"
        SearchablePDF["Searchable PDF"]
        TextOutput["Text Files"]
        JsonlOutput["JSONL Output"]
    end
    
    PDF --> DocServer
    XPS --> DocServer
    EPUB --> DocServer
    
    DocServer --> MissionDOC
    ExtractionModes --> MissionDOC
    
    MissionDOC --> SearchablePDF
    MissionDOC --> TextOutput
    MissionDOC --> JsonlOutput
```

Sources: [UmiOCR-data/py_src/server/doc_server.py]()

Key features:
- Support for PDF, XPS, EPUB, MOBI, FB2, CBZ
- Multiple extraction modes for mixed content documents
- Searchable PDF output
- Page range selection
- Ignore area functionality for headers/footers
- Password protection support

### QR Code Processing

QR Code functionality for scanning and generating QR codes and barcodes.

```mermaid
flowchart TB
    subgraph "Scanning"
        ImageInput["Image with QR/Barcode"]
        Scanner["QR/Barcode Scanner"]
        DecodedText["Decoded Text"]
    end
    
    subgraph "Generation"
        TextInput["Input Text"]
        Generator["QR Code Generator"]
        QROutput["Generated QR Code"]
        Protocols["19 Supported Protocols"]
    end
    
    ImageInput --> Scanner
    Scanner --> DecodedText
    
    TextInput --> Generator
    Protocols --> Generator
    Generator --> QROutput
```

Sources: [README.md:168-234]()

Key features:
- Scanning QR codes and barcodes from images
- Support for 19 protocols including QRCode, DataMatrix, PDF417, etc.
- Generate QR codes with configurable parameters
- Multi-code detection within a single image
- Error correction level configuration

## Common OCR Features

### Text Block Post-Processing

Text Block Post-Processing Unit (TBPU) is a key component that organizes OCR results into readable text.

```mermaid
flowchart LR
    subgraph "OCR Engine Output"
        RawBlocks["Raw Text Blocks
        with Coordinates"]
    end
    
    subgraph "TBPU Processing"
        IgnoreFilter["Ignore Area Filter"]
        LayoutParser["Layout Parser"]
        ParsingSchemes["Parsing Schemes:
        - Multi-column
        - Single-column
        - Code block
        - Vertical text"]
    end
    
    subgraph "Final Output"
        FormattedText["Formatted Text"]
    end
    
    RawBlocks --> IgnoreFilter
    IgnoreFilter --> LayoutParser
    ParsingSchemes --> LayoutParser
    LayoutParser --> FormattedText
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:105-114]()

OCR text post-processing organizes raw text blocks into readable formats with various layout options:

- **Multi-column with natural paragraph breaks**: Detects column layouts and formats text with paragraph breaks
- **Single-column options**: Various formatting options for single-column text
- **Code block preservation**: Maintains indentation and spacing for code snippets
- **Vertical text support**: Handles vertical text layouts (requires OCR engine support)

### Ignore Areas

Ignore Areas functionality allows excluding specific regions from OCR processing.

```mermaid
flowchart TB
    subgraph "Original Image"
        Image["Image with Watermarks/Headers"]
    end
    
    subgraph "Ignore Area Configuration"
        Editor["Ignore Area Editor"]
        Rectangles["Rectangle Selection"]
        PageRange["Page Range Setting"]
    end
    
    subgraph "OCR Processing"
        FilteredImage["Filtered Image Content"]
        OCREngine["OCR Engine"]
    end
    
    Image --> Editor
    Editor --> Rectangles
    Editor --> PageRange
    
    Rectangles --> FilteredImage
    PageRange --> FilteredImage
    FilteredImage --> OCREngine
```

Sources: [README.md:192-202]()

Key aspects:
- Define rectangular areas to exclude from OCR
- Particularly useful for watermarks, logos, headers/footers
- Works by filtering text blocks that fall within ignore areas
- For documents, page range can be specified for ignore areas
- Rectangle areas can be drawn visually in the editor

## OCR Engine Integration

Umi-OCR supports multiple OCR engines through a plugin architecture.

```mermaid
flowchart TB
    subgraph "OCR Engines"
        PaddleOCR["PaddleOCR-json"]
        RapidOCR["RapidOCR-json"]
        PluginAPI["Plugin API"]
    end
    
    subgraph "Integration Layer"
        OCRApi["OCR API Interface"]
        MissionOCR["MissionOCR"]
    end
    
    subgraph "Configuration"
        GlobalSettings["Global Settings"]
        EngineOptions["Engine-specific Options"]
    end
    
    PaddleOCR --> PluginAPI
    RapidOCR --> PluginAPI
    PluginAPI --> OCRApi
    
    GlobalSettings --> MissionOCR
    EngineOptions --> MissionOCR
    
    OCRApi --> MissionOCR
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:124-142]()

Features:
- Support for multiple OCR engines (PaddleOCR-json, RapidOCR-json)
- Extensible plugin architecture
- Engine-specific configuration options
- Common API interface
- Language recognition libraries bundled with engines

## Integration and API

Umi-OCR can be integrated with other applications through command line and HTTP interfaces.

```mermaid
flowchart LR
    subgraph "External Systems"
        Scripts["Scripts"]
        Apps["Applications"]
        WebServices["Web Services"]
    end
    
    subgraph "Integration Interfaces"
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "Umi-OCR Core"
        MissionSystem["Mission System"]
        OCRFeatures["OCR Features"]
    end
    
    Scripts --> CLI
    Apps --> CLI
    Apps --> HTTP
    WebServices --> HTTP
    
    CLI --> MissionSystem
    HTTP --> MissionSystem
    MissionSystem --> OCRFeatures
```

Sources: [README.md:249-252]()

Both interfaces provide access to the core OCR functionality:
- Screenshot capturing and OCR
- Batch image processing
- Document OCR
- QR code scanning and generation
- Text post-processing options

## Supported File Formats

| Feature | Input Formats | Output Formats |
|---------|--------------|----------------|
| Screenshot OCR | Screen capture, clipboard images | Text, clipboard text |
| Batch OCR | JPG, JPEG, PNG, WEBP, BMP, TIFF | TXT, JSONL, MD, CSV(Excel) |
| Document OCR | PDF, XPS, EPUB, MOBI, FB2, CBZ | Searchable PDF, TXT, JSONL, CSV |
| QR Code | Images with QR/barcodes, text input | Text, QR code images |

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:20-30](), [README.md:210-214]()

## Threading and Performance

Umi-OCR uses a thread pool for asynchronous OCR processing, enabling non-blocking operation.

```mermaid
flowchart LR
    subgraph "UI Thread"
        UI["User Interface"]
        Events["User Events"]
    end
    
    subgraph "Thread Pool"
        GlobalThreadPool["GlobalThreadPool"]
        Runnable["OCR Runnable Tasks"]
    end
    
    subgraph "OCR Processing"
        MissionManager["Mission Manager"]
        OCREngine["OCR Engine"]
    end
    
    UI --> Events
    Events --> GlobalThreadPool
    GlobalThreadPool --> Runnable
    Runnable --> MissionManager
    MissionManager --> OCREngine
    OCREngine -.-> UI
```

Sources: [UmiOCR-data/py_src/utils/thread_pool.py]()

Key aspects:
- Asynchronous task execution through `QThreadPool`
- Automatic thread pool expansion when needed
- Non-blocking UI during OCR processing
- Task callbacks for progress updates and results notification

In conclusion, Umi-OCR provides a comprehensive set of OCR features with a flexible and efficient architecture. The mission-based design allows for handling various types of OCR tasks with a consistent interface, while the modular components like text post-processing and ignore areas enhance the quality and usability of OCR results.

---

# Page: Screenshot OCR

# Screenshot OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/image_controller/image_connector.py](UmiOCR-data/py_src/image_controller/image_connector.py)
- [UmiOCR-data/py_src/image_controller/image_provider.py](UmiOCR-data/py_src/image_controller/image_provider.py)
- [UmiOCR-data/py_src/image_controller/screenshot_controller.py](UmiOCR-data/py_src/image_controller/screenshot_controller.py)
- [UmiOCR-data/qt_res/qml/ImageManager/ImageManager.qml](UmiOCR-data/qt_res/qml/ImageManager/ImageManager.qml)
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml](UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml)
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotWindowComp.qml](UmiOCR-data/qt_res/qml/ImageManager/ScreenshotWindowComp.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml](UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml)
- [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml](UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml)

</details>



Screenshot OCR is a core feature of Umi-OCR that allows users to capture screenshots from the screen and perform OCR (Optical Character Recognition) on the captured images. This feature supports single-click screen capture, region selection, clipboard integration, and automatic text extraction. For information about batch processing multiple images, see [Batch OCR](#4.2).

## Overview

Screenshot OCR provides a streamlined workflow for quickly capturing text from any area of the screen. The feature is designed with both convenience and flexibility in mind, offering various methods to input images:

- Screen capture with area selection
- Repeated screen capture using previously selected area
- Paste images from clipboard
- Drag and drop image files

After image acquisition, the system automatically processes the image, extracts text, and displays the results. Users can view both the original image with overlaid text boxes and the extracted text.

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:1-14]()

## Architecture

The Screenshot OCR feature integrates with multiple components of the Umi-OCR system, including image management, OCR processing, and results handling.

### Component Diagram

```mermaid
flowchart TD
    subgraph "UI Layer"
        ScreenshotOCR["ScreenshotOCR.qml"]
        ScreenshotOcrConfigs["ScreenshotOcrConfigs"]
        DoubleSwitchableLayout["DoubleSwitchableLayout"]
        ImageWithText["ImageWithText"]
        ResultsTableView["ResultsTableView"]
    end

    subgraph "Screenshot System"
        ImageManager["ImageManager.qml"]
        ScreenshotManager["ScreenshotManager.qml"]
        ScreenshotWindowComp["ScreenshotWindowComp.qml"]
    end

    subgraph "Backend Controllers"
        ImageConnector["ImageConnector"]
        PixmapProvider["PixmapProvider"]
        ScreenshotController["ScreenshotController"]
    end

    subgraph "OCR Processing"
        OCR["OCR Engine"]
        TextProcessing["Text Post-Processing"]
    end

    ScreenshotOCR --> |"uses"| ScreenshotOcrConfigs
    ScreenshotOCR --> |"contains"| DoubleSwitchableLayout
    DoubleSwitchableLayout --> |"contains"| ImageWithText
    DoubleSwitchableLayout --> |"contains"| ResultsTableView

    ScreenshotOCR --> |"calls"| ImageManager
    ImageManager --> |"manages"| ScreenshotManager
    ScreenshotManager --> |"creates"| ScreenshotWindowComp

    ImageManager --> |"uses"| ImageConnector
    ImageConnector --> |"uses"| ScreenshotController
    ScreenshotController --> |"uses"| PixmapProvider
    
    ScreenshotOCR --> |"calls Python"| OCR
    OCR --> |"produces results for"| TextProcessing
    TextProcessing --> |"returns to"| ScreenshotOCR
```

Sources: 
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:12-14]()
- [UmiOCR-data/qt_res/qml/ImageManager/ImageManager.qml:1-32]()
- [UmiOCR-data/py_src/image_controller/image_connector.py:1-41]()

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant SOCR as "ScreenshotOCR.qml"
    participant ImgMgr as "ImageManager"
    participant SSMgr as "ScreenshotManager"
    participant SSWin as "ScreenshotWindowComp"
    participant SSCtrl as "ScreenshotController"
    participant PixProv as "PixmapProvider"
    participant OCREngine as "OCR Engine"
    
    User->>SOCR: Initiates screenshot
    SOCR->>ImgMgr: screenshot()
    ImgMgr->>SSMgr: screenshot(callback)
    SSMgr->>SSCtrl: getScreenshot()
    SSCtrl->>PixProv: addPixmap()
    PixProv-->>SSCtrl: Return imgID
    SSCtrl-->>SSMgr: Return grabList
    SSMgr->>SSWin: Create window for each screen
    SSWin-->>User: Display selection UI
    User->>SSWin: Select area
    SSWin->>SSMgr: ssEnd(area info)
    SSMgr->>SSCtrl: getClipImgID()
    SSCtrl->>PixProv: getPixmap/addPixmap
    PixProv-->>SSCtrl: Return clipImgID
    SSCtrl-->>SSMgr: Return clipImgID
    SSMgr-->>SOCR: screenshotEnd(clipImgID)
    SOCR->>OCREngine: ocrImgID(clipID, config)
    OCREngine-->>SOCR: Return OCR results
    SOCR-->>User: Display results
```

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:20-40]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml:14-67]()
- [UmiOCR-data/py_src/image_controller/screenshot_controller.py:16-70]()

## User Interface Components

The Screenshot OCR interface is built around a flexible layout system that can adapt to different window sizes and usage patterns.

### Layout Structure

```mermaid
graph TD
    subgraph "TabPage"
        SOCR["ScreenshotOCR"]
        LCTRL["Left Control Panel"]
        DSL["DoubleSwitchableLayout"]
    end
    
    subgraph "Panel A: Image Display"
        TopCtrl["Top Control Bar"]
        ImgText["ImageWithText"]
    end
    
    subgraph "Panel B: Results & Settings"
        TabPanel["TabPanel"]
        Configs["Configuration Panel"]
        Results["ResultsTableView"]
    end
    
    SOCR --> LCTRL
    SOCR --> DSL
    DSL --> |"itemA"| "Panel A: Image Display"
    DSL --> |"itemB"| "Panel B: Results & Settings"
    "Panel A: Image Display" --> TopCtrl
    "Panel A: Image Display" --> ImgText
    "Panel B: Results & Settings" --> TabPanel
    TabPanel --> Configs
    TabPanel --> Results
```

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:232-479]()

### Control Elements

The Screenshot OCR interface provides multiple control options for the user:

1. **Main Control Buttons**:
   - Screenshot button - initiates the screenshot process
   - Paste button - processes images from clipboard
   - Stop button - cancels ongoing OCR tasks

2. **Image Display Controls**:
   - Text overlay toggle - shows/hides recognized text boxes on the image
   - Menu button - access additional image options
   - Save button - saves the current image
   - Image size controls - adjusts image display (fit to window/actual size)

3. **Results Tab**:
   - Displays OCR results in a table format
   - Provides text selection and copying functionality

4. **Settings Tab**:
   - Contains configuration options specific to Screenshot OCR

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:298-476]()

## Core Functionality

### Screenshot Capture Process

The Screenshot OCR feature uses a multi-step process to capture and process screenshots:

1. **Initiation**: The user clicks the screenshot button or uses a configured hotkey.
2. **Screen Capture**: The system captures all connected screens.
3. **Area Selection**: A transparent overlay window appears, allowing the user to select an area.
4. **Image Processing**: The selected area is cropped and prepared for OCR.
5. **OCR Processing**: The image is sent to the OCR engine for text recognition.
6. **Results Display**: Recognized text and the image with text overlays are shown.

This process is implemented through a chain of function calls across multiple components:

1. `screenshot()` in ScreenshotOCR.qml initiates the process
2. The request is passed to ImageManager's screenshot function
3. ScreenshotManager takes over to handle the actual screenshot capture
4. ScreenshotWindowComp provides the UI for area selection
5. Once the selection is complete, the area info is passed back to ScreenshotOCR.qml
6. The image is then processed by the OCR engine

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:20-40]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml:14-67]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotWindowComp.qml:1-204]()

### Selection Window

When capturing a screenshot, a specialized window is created to allow users to select the area they want to OCR:

1. The window is a frameless, top-level window that covers the entire screen
2. It displays the captured screen image as a background
3. When the user clicks and drags, a selection rectangle is drawn
4. Visual aids include a cross-hair cursor and highlighting of the selected area
5. Right-clicking cancels the selection process
6. When the selection is complete, the coordinates are passed back to the system

The selection window includes:
- A semi-transparent overlay to dim the screen
- A rectangle border to show the selected area
- Cross-hair indicators for precise selection

Sources:
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotWindowComp.qml:10-204]()

### Clipboard Integration

Screenshot OCR provides robust clipboard integration:

1. **Paste from Clipboard**: 
   - The `paste()` function retrieves content from the clipboard
   - It handles images, file paths, and text
   - Images and valid image paths are sent to the OCR engine

2. **Copy to Clipboard**:
   - OCR results can be automatically copied to clipboard
   - This behavior is configurable in settings

3. **Drag and Drop Support**:
   - Images can be dragged directly into the Screenshot OCR interface
   - Dropped files are processed using the `ocrPaths()` function

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:60-102]()
- [UmiOCR-data/py_src/image_controller/screenshot_controller.py:71-101]()

### Results Handling

OCR results are processed and displayed in multiple ways:

1. **Results Table**:
   - Results are added to the ResultsTableView component
   - Each entry includes metadata like processing time and status

2. **Image Overlay**:
   - Text boxes are displayed on the image to show detected regions
   - This can be toggled on/off with a checkbox

3. **Notifications**:
   - System notifications with the OCR results
   - Configurable notification types (system notification, in-app notification)

4. **Automatic Actions**:
   - Results can be automatically copied to clipboard
   - The main window can be automatically brought to front after OCR

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:170-229]()

## Advanced Features

### Repeat Screenshot

The repeat screenshot feature allows users to quickly OCR the same screen area without having to select it again:

1. The system stores the coordinates of the previously selected area
2. When repeat screenshot is triggered, it captures the screen and crops to those coordinates
3. The cropped image is sent directly to the OCR engine

This is particularly useful for monitoring changing content in a specific screen area.

```mermaid
flowchart LR
    User["User triggers\nRepeat Screenshot"] --> ReScreenshot["reScreenshot()"]
    ReScreenshot --> CheckLast["Check for last\nselection area"]
    CheckLast --> |"Area exists"| Capture["Capture screens"]
    CheckLast --> |"No area"| Error["Error message"]
    Capture --> Find["Find matching screen"]
    Find --> |"Screen found"| Crop["Crop to previous\ncoordinates"]
    Find --> |"Screen not found"| NotFound["Error message"]
    Crop --> OCR["Process with OCR"]
    OCR --> Display["Display results"]
```

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:20-26]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml:68-110]()

### Automated Screenshot

The Screenshot OCR feature includes an API for programmatic screenshots, allowing other parts of the application or external scripts to take screenshots of specific areas:

1. The `autoScreenshot(rect, screen)` function allows capturing a specific rectangle on a specific screen
2. The rectangle is defined by `[x, y, width, height]` coordinates
3. The screen is specified by index number

This feature enables automation scenarios and integration with other parts of the application.

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:43-58]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml:112-132]()

### Window Management

The Screenshot OCR feature includes intelligent window management:

1. **Window Hiding During Screenshot**:
   - The main window can be automatically hidden during screenshot to avoid capturing itself
   - This is configurable in settings

2. **Automatic Window Popup**:
   - After OCR completes, the main window can automatically be brought to front
   - This behavior is controlled by the `popMainWindow()` function and related settings

3. **Multi-Monitor Support**:
   - The system handles multiple monitors correctly
   - Each monitor gets its own screenshot and selection window

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:128-140]()
- [UmiOCR-data/qt_res/qml/ImageManager/ScreenshotManager.qml:137-161]()

## Configuration Options

Screenshot OCR offers various configuration options to customize its behavior. These settings are stored in the system's configuration system and are accessible through the Settings tab.

Key configuration categories include:

1. **Hotkeys**:
   - Screenshot hotkey
   - Paste hotkey
   - Repeat screenshot hotkey

2. **OCR Engine Settings**:
   - OCR engine selection
   - Language selection
   - Recognition mode

3. **Action Settings**:
   - Auto-copy results to clipboard
   - Popup main window after OCR
   - Notification type

4. **Image Processing**:
   - Text box post-processing
   - Ignore regions

All settings are saved and loaded through the configuration system, which allows for persistent user preferences.

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:15]()

## System Integration

### Event System

Screenshot OCR integrates with the application's event system to handle global hotkeys and system tray interactions:

1. **Event Subscription**:
   - The component subscribes to events like screenshot, paste, etc.
   - Event handlers are linked to the corresponding functions

2. **System Tray Integration**:
   - Screenshot and paste functions are added to the system tray menu
   - These provide quick access to core functionality

3. **Event Cleanup**:
   - Events are properly unsubscribed when the page is closed
   - This prevents memory leaks and unintended behavior

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:142-160]()

### Python-QML Communication

Screenshot OCR uses a bridging mechanism to communicate between the QML frontend and Python backend:

1. **Python to QML**:
   - Python functions call registered QML callbacks like `onOcrGet` and `onOcrEnd`
   - These functions update the UI with OCR results and status

2. **QML to Python**:
   - QML calls Python functions via the `callPy` method
   - Functions like `ocrImgID` and `msnStop` handle the OCR processing and control

3. **Image Transfer**:
   - Images are transferred using the PixmapProvider system
   - This allows efficient sharing of image data between Python and QML

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:162-196]()
- [UmiOCR-data/py_src/image_controller/image_provider.py:1-234]()

## Comparison with Other OCR Features

The table below compares Screenshot OCR with other OCR features in Umi-OCR:

| Feature | Screenshot OCR | Batch OCR | Document OCR | QR Code |
|---------|---------------|-----------|--------------|---------|
| Primary Use | Quick screen capture | Multiple image files | PDF/documents | QR/barcodes |
| Interface | Interactive selection | File selection | File selection | Similar to Screenshot |
| Input Sources | Screen, clipboard | File system | File system | Screen, clipboard |
| Processing | One image at a time | Multiple images | Document pages | One image at a time |
| Specialized For | Immediate screen content | Bulk processing | Document structure | Code scanning |
| UI Pattern | Image + results | Files list + results | Files list + results | Image + results |

Sources:
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:1-484]()
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml:1-312]()
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml:1-464]()

---

# Page: Batch OCR

# Batch OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/ocr/output/__init__.py](UmiOCR-data/py_src/ocr/output/__init__.py)
- [UmiOCR-data/py_src/ocr/output/output.py](UmiOCR-data/py_src/ocr/output/output.py)
- [UmiOCR-data/py_src/ocr/output/output_csv.py](UmiOCR-data/py_src/ocr/output/output_csv.py)
- [UmiOCR-data/py_src/ocr/output/output_jsonl.py](UmiOCR-data/py_src/ocr/output/output_jsonl.py)
- [UmiOCR-data/py_src/ocr/output/output_md.py](UmiOCR-data/py_src/ocr/output/output_md.py)
- [UmiOCR-data/py_src/ocr/output/output_txt.py](UmiOCR-data/py_src/ocr/output/output_txt.py)
- [UmiOCR-data/py_src/ocr/output/output_txt_individual.py](UmiOCR-data/py_src/ocr/output/output_txt_individual.py)
- [UmiOCR-data/py_src/ocr/output/output_txt_plain.py](UmiOCR-data/py_src/ocr/output/output_txt_plain.py)
- [UmiOCR-data/py_src/ocr/output/tools.py](UmiOCR-data/py_src/ocr/output/tools.py)
- [UmiOCR-data/py_src/tag_pages/BatchOCR.py](UmiOCR-data/py_src/tag_pages/BatchOCR.py)
- [UmiOCR-data/py_src/utils/file_finder.py](UmiOCR-data/py_src/utils/file_finder.py)
- [UmiOCR-data/py_src/utils/utils_connector.py](UmiOCR-data/py_src/utils/utils_connector.py)
- [UmiOCR-data/qt_res/qml/MainWindow/AsynFilesLoader.qml](UmiOCR-data/qt_res/qml/MainWindow/AsynFilesLoader.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DropArea_.qml](UmiOCR-data/qt_res/qml/Widgets/DropArea_.qml)

</details>



## Purpose and Overview

The Batch OCR feature enables users to process multiple image files for optical character recognition (OCR) in a single operation. This module handles the loading of image files, queuing of OCR tasks, processing of results, and saving output in various formats. For other OCR modes, see [Screenshot OCR](#4.1) or [Document OCR](#4.3).

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:1-4]()

## System Architecture

### Batch OCR Component Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["BatchOCR UI Component"]
        DropArea["DropArea_"]
        AsynLoader["AsynFilesLoader"]
    end
    
    subgraph "Core Components"
        BatchOCR["BatchOCR Class"]
        FileFinder["file_finder Module"]
        MissionOCR["MissionOCR"]
    end
    
    subgraph "Output System"
        OutputManager["Output Classes"]
        OutputTxt["OutputTxt"]
        OutputCsv["OutputCsv"]
        OutputMD["OutputMD"]
        OutputJsonl["OutputJsonl"]
        OutputTxtPlain["OutputTxtPlain"]
        OutputTxtIndividual["OutputTxtIndividual"]
    end
    
    UI --> |"msnPaths(paths, argd)"| BatchOCR
    UI --> |"msnStop/Pause/Resume()"| BatchOCR
    DropArea --> |"callback(urls)"| AsynLoader
    AsynLoader --> |"asynFindFiles()"| FileFinder
    FileFinder --> |"paths list"| BatchOCR
    BatchOCR --> |"addMissionList()"| MissionOCR
    BatchOCR --> |"_initOutputList()"| OutputManager
    MissionOCR --> |"_onGet callback"| BatchOCR
    BatchOCR --> |"print(res)"| OutputManager
    OutputManager --> OutputTxt
    OutputManager --> OutputCsv
    OutputManager --> OutputMD
    OutputManager --> OutputJsonl
    OutputManager --> OutputTxtPlain
    OutputManager --> OutputTxtIndividual
```

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:9-13](), [UmiOCR-data/py_src/utils/file_finder.py:12-15](), [UmiOCR-data/py_src/ocr/output/__init__.py:1-9]()

### Data Flow

```mermaid
sequenceDiagram
    participant UI as QML Interface
    participant BC as BatchOCR
    participant FF as FileFinder
    participant MO as MissionOCR
    participant OP as Output Classes
    
    UI->>BC: msnPaths(paths, argd)
    BC->>BC: _preprocessArgd(argd, path)
    BC->>BC: _initOutputList(argd)
    BC->>MO: addMissionList(msnInfo, msnList)
    
    MO-->>BC: _onStart(msnInfo)
    
    loop For each file
        MO-->>BC: _onReady(msnInfo, msn)
        BC->>UI: onOcrReady(path)
        MO-->>BC: _onGet(msnInfo, msn, res)
        BC->>BC: Add filename and dir to res
        BC->>OP: print(res)
        BC->>UI: onOcrGet(path, res)
    end
    
    MO-->>BC: _onEnd(msnInfo, msg)
    BC->>OP: onEnd()
    BC->>UI: onOcrEnd(msg, msnID)
```

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:24-47](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:135-180]()

## Key Components and Functionality

### BatchOCR Class

The `BatchOCR` class serves as the controller for batch OCR operations. It extends the base `Page` class and manages:

1. Task submission and control
2. Configuration preprocessing
3. Output format initialization
4. Result handling and forwarding to outputs

Key methods:

| Method | Description |
|--------|-------------|
| `msnPaths(paths, argd)` | Entry point for starting OCR on multiple files with configuration |
| `_preprocessArgd(argd, path0)` | Validates and prepares configuration parameters |
| `_initOutputList(argd)` | Creates output handlers based on selected formats |
| `msnStop()`, `msnPause()`, `msnResume()` | Control task execution state |
| `_onGet(msnInfo, msn, res)` | Process OCR results and send to output handlers |

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:15-46](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:116-123]()

### File Finding System

The file finding system handles locating and filtering image files for processing:

1. **Synchronous File Finding**:
   - `findFiles(paths, sufType, isRecurrence)` - Searches for files with specified extensions
   - Returns a list of absolute file paths

2. **Asynchronous File Finding**:
   - `asynFindFiles(paths, sufType, isRecurrence, completeKey, updateKey, updateTime)` 
   - Searches in background and publishes progress events
   - Integrates with UI through event system

The system supports both direct file paths and directory searching, with optional recursion into subdirectories.

Sources: [UmiOCR-data/py_src/utils/file_finder.py:25-61](), [UmiOCR-data/py_src/utils/file_finder.py:67-131]()

### Output System

The output system handles saving OCR results in various formats. The core components are:

1. **Base Output Class**:
   - Defines common interface for output handlers
   - Provides default implementations for standard operations

2. **Format-Specific Classes**:
   - `OutputTxt`: Standard text file with headers and formatting
   - `OutputTxtPlain`: Plain text without formatting
   - `OutputTxtIndividual`: Individual text files for each image
   - `OutputCsv`: CSV format with columns for filename, text, and path
   - `OutputMD`: Markdown format with images and text
   - `OutputJsonl`: JSON Lines format for structured data

Output configuration options:

| Option | Description |
|--------|-------------|
| `outputDir` | Target directory for output files |
| `outputDirType` | "source" (original directory) or "specify" (custom path) |
| `outputFileName` | Base filename for outputs, supports formatting tokens |
| `ignoreBlank` | Whether to skip images with no recognized text |

Sources: [UmiOCR-data/py_src/ocr/output/output.py:1-32](), [UmiOCR-data/py_src/ocr/output/__init__.py:10-30]()

## Workflow

### Configuration Processing

When batch OCR is initiated, the system first processes the configuration:

1. Determines output directory (original or custom)
2. Creates any necessary directories
3. Formats timestamps for filenames
4. Validates generated filenames for system compatibility
5. Initializes selected output formats

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:48-92](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:94-114]()

### Mission Creation and Execution

The batch OCR process uses the mission system for asynchronous execution:

```mermaid
flowchart LR
    subgraph "Mission Creation"
        Config["Configuration"]
        Paths["File Paths"]
        Callbacks["Callback Functions"]
    end
    
    subgraph "Mission Execution"
        Queue["Mission Queue"]
        Processing["OCR Processing"]
        Results["Results Handling"]
    end
    
    subgraph "Output Generation"
        TextProc["Text Processing"]
        FileOutput["File Output"]
    end
    
    Config --> |"msnInfo"| Queue
    Paths --> |"msnList"| Queue
    Callbacks --> Queue
    Queue --> Processing
    Processing --> Results
    Results --> TextProc
    TextProc --> FileOutput
```

The mission system provides lifecycle events:
- `_onStart`: Mission queue has started
- `_onReady`: A specific file is about to be processed
- `_onGet`: A file has been processed, results available
- `_onEnd`: All files have been processed or error occurred

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:26-41](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:135-180]()

### Result Handling

When OCR results are received for a file:

1. File metadata (filename, directory) is added to the result
2. Each configured output format processes the result
3. UI is updated with the result information
4. When all files are processed, output files are finalized

The result structure contains:
- `code`: Status code (100 = success, 101 = no text, other = error)
- `data`: For successful OCR, contains text blocks with position data
- `path`: Path to the original file
- `fileName`: Added by BatchOCR, contains just the filename
- `dir`: Added by BatchOCR, contains just the directory

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:145-160](), [UmiOCR-data/py_src/ocr/output/tools.py:1-9]()

## User Interface Integration

The Batch OCR system integrates with the QML-based user interface through several components:

### Drop Area

The `DropArea_` component allows users to drag and drop files or folders:
- Accepts file/folder URLs
- Converts URLs to system paths
- Calls a callback function with valid paths

Sources: [UmiOCR-data/qt_res/qml/Widgets/DropArea_.qml:1-29]()

### Asynchronous File Loader

The `AsynFilesLoader` handles loading large sets of files:
- Shows progress information during file loading
- Uses the file finder's asynchronous API
- Manages event subscriptions for updates
- Provides callbacks when loading completes

Sources: [UmiOCR-data/qt_res/qml/MainWindow/AsynFilesLoader.qml:1-49]()

### UI Callbacks

The BatchOCR class provides callbacks for UI updates:
- `onOcrReady`: Notifies when a file is about to be processed
- `onOcrGet`: Delivers OCR results for a processed file
- `onOcrEnd`: Signals completion of the entire batch
- `onPreview`: Provides results for preview functionality

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:143](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:160](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:177](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:180]()

## Output Format Details

### Common Output Format Features

All output formats share these behaviors:
- Can write to original file directory or specified location
- Support custom filename patterns with date/time variables
- Can optionally ignore images with no recognized text
- Provide error handling for file creation/writing failures

Sources: [UmiOCR-data/py_src/ocr/output/output.py:1-32]()

### Text Output Formats

1. **Standard Text (txt)**:
   - Includes file headers and separators
   - Groups all results in a single file
   - Maintains original file order

2. **Plain Text (txtPlain)**:
   - Contains only recognized text without metadata
   - Adds newlines between text blocks
   - Excludes images with no text

3. **Individual Text (txtIndividual)**:
   - Creates a separate .txt file for each image
   - Uses original filename as base
   - Can be saved alongside original images

Sources: [UmiOCR-data/py_src/ocr/output/output_txt.py:1-34](), [UmiOCR-data/py_src/ocr/output/output_txt_plain.py:1-30](), [UmiOCR-data/py_src/ocr/output/output_txt_individual.py:1-36]()

### Structured Data Formats

1. **CSV**:
   - Creates a table with columns for name, text, and path
   - Handles encoding detection for maximum compatibility
   - Handles error cases

2. **JSONL**:
   - Each line contains a complete JSON object with OCR results
   - Preserves full result structure including position data
   - UTF-8 encoded for universal compatibility

3. **Markdown**:
   - Includes embedded image references
   - Formats text as blockquotes
   - Creates relative image links for portability

Sources: [UmiOCR-data/py_src/ocr/output/output_csv.py:1-70](), [UmiOCR-data/py_src/ocr/output/output_jsonl.py:1-25](), [UmiOCR-data/py_src/ocr/output/output_md.py:1-47]()

## Error Handling

The Batch OCR system implements comprehensive error handling:

1. **Directory Creation**:
   - Validates output directory existence
   - Attempts to create directories if missing
   - Reports errors if creation fails

2. **File Name Validation**:
   - Checks for illegal characters in generated filenames
   - Prevents creation of invalid files
   - Reports specific validation failures

3. **OCR Processing**:
   - Captures and reports OCR engine errors
   - Distinguishes between "no text found" and actual errors
   - Provides error details in output files

4. **Output Generation**:
   - Handles file creation and writing exceptions
   - Reports specific error information
   - Continues processing where possible

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:54-64](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:84-89](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:154-158](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:171-175]()

## Integration with Mission System

The Batch OCR functionality integrates with the Mission System (detailed in [Mission System](#2.1)) through:

1. **Mission Queue Management**:
   - Adding task lists with `MissionOCR.addMissionList`
   - Controlling execution with `stopMissionList`, `pauseMissionList`, and `resumeMissionList`

2. **Callback Registration**:
   - Registering lifecycle event handlers
   - Receiving asynchronous results

3. **Task Prioritization**:
   - Preview tasks for immediate feedback
   - Full batch processing for comprehensive results

Sources: [UmiOCR-data/py_src/tag_pages/BatchOCR.py:41](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:116-123](), [UmiOCR-data/py_src/tag_pages/BatchOCR.py:127-132]()

---

# Page: Document OCR

# Document OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/mission/doc_preview_connector.py](UmiOCR-data/py_src/mission/doc_preview_connector.py)
- [UmiOCR-data/py_src/mission/mission_doc.py](UmiOCR-data/py_src/mission/mission_doc.py)
- [UmiOCR-data/py_src/ocr/output/output_pdf_layered.py](UmiOCR-data/py_src/ocr/output/output_pdf_layered.py)
- [UmiOCR-data/py_src/ocr/output/output_pdf_one_layer.py](UmiOCR-data/py_src/ocr/output/output_pdf_one_layer.py)
- [UmiOCR-data/py_src/tag_pages/BatchDOC.py](UmiOCR-data/py_src/tag_pages/BatchDOC.py)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml](UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml)

</details>



Document OCR is a core processing module in Umi-OCR that enables the recognition and extraction of text from document files such as PDFs, EPUBs, and other supported formats. This functionality converts documents into searchable, editable text while offering various output options and processing configurations.

For information about processing individual image files, see [Batch OCR](#4.2).

## Overview

The Document OCR system processes document files by:

1. Loading and parsing the document structure
2. Extracting text and images from each page
3. Applying OCR to images as needed
4. Post-processing the recognized text
5. Generating output in various formats

The module supports multiple document formats, extraction modes, and output options, with capabilities for handling document encryption, rotation, and page-level control.

```mermaid
flowchart TD
    Document["Document Files\n(.pdf, .epub, etc.)"] --> MissionDOC["MissionDOC\nDocument Task Manager"]
    MissionDOC --> DocProcess["Document Processing"]
    
    subgraph "Document Processing"
      LoadDoc["Document Loading\n(PyMuPDF)"] --> PageExtract["Page Content Extraction"]
      PageExtract --> ExtMode["Extraction Mode Selection"]
      ExtMode --> TextExtract["Text Extraction"]
      ExtMode --> ImgExtract["Image Extraction"]
      ImgExtract --> MissionOCR["OCR Processing\n(MissionOCR)"]
      TextExtract --> |"Direct text"| TextMerge["Text Merging"]
      MissionOCR --> |"OCR results"| TextMerge
      TextMerge --> TBPU["Text Post-Processing\n(TBPU)"]
    end
    
    TBPU --> OutputFormats["Output Formats"]
    
    subgraph "Output Formats"
      PDFLayered["Layered PDF\n(searchable)"]
      PDFOneLayer["Single-layer PDF\n(text only)"]
      TextFormats["Text Formats\n(txt, csv, jsonl)"]
    end
```

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:1-154](), [UmiOCR-data/py_src/tag_pages/BatchDOC.py:1-44]()

## Supported Document Formats

Umi-OCR's Document OCR module supports various document formats through the PyMuPDF library:

| Format | Description | File Extension |
|--------|-------------|----------------|
| PDF | Portable Document Format | .pdf |
| XPS | XML Paper Specification | .xps |
| EPUB | Electronic Publication | .epub |
| MOBI | Mobipocket e-book format | .mobi |
| FB2 | FictionBook e-book format | .fb2 |
| CBZ | Comic Book ZIP archive | .cbz |

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:22-30](), [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml:252]()

## Core Components

### Document OCR Task Manager

The Document OCR system is built around the `MissionDOC` task manager (an instance of `_MissionDocClass`), which handles:

1. Document loading and authentication
2. Page range selection and management
3. Content extraction
4. OCR integration
5. Result processing and callback handling

```mermaid
classDiagram
    class Mission {
        +_schedulingMode
        +addMissionList()
        +msnTask()
    }
    
    class _MissionDocClass {
        +_schedulingMode = "1234"
        +_minInterval = 0.1
        +_lastCallTime
        +addMission(msnInfo, msnPath, pageRange, pageList, password)
        +msnTask(msnInfo, pno)
        +getDocInfo(path)
        -_preOnEnd(msnInfo, msg)
    }
    
    class MissionOCR {
        +addMissionWait()
    }
    
    Mission <|-- _MissionDocClass
    _MissionDocClass ..> MissionOCR : uses
    
    note for _MissionDocClass "Global instance: MissionDOC"
```

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:69-372]()

### BatchDOC Page

The `BatchDOC` page class manages the document OCR workflow and user interface interaction:

1. Handles document queuing and task management
2. Controls the OCR process flow
3. Manages document output generation
4. Provides UI feedback and progress updates

```mermaid
classDiagram
    class Page {
        +callQmlInMain()
    }
    
    class BatchDOC {
        -_msnID: string
        -_pauseMsnID: string
        -_queuedDocs: list
        -_argd: dict
        -_docArgd: dict
        +msnDocs(docs, argd)
        +msnStop()
        +msnPause()
        +msnResume()
        -_initOutputList(argd, path, pageRange, pageCount, password)
        -_runNewDoc()
        -_onStart(msnInfo)
        -_onReady(msnInfo, page)
        -_onGet(msnInfo, page, res)
        -_onEnd(msnInfo, msg)
    }
    
    class MissionDOC {
        +addMission()
        +stopMissionList()
        +pauseMissionList()
        +resumeMissionList()
    }
    
    class Output {
        +print()
        +onEnd()
    }
    
    Page <|-- BatchDOC
    BatchDOC ..> MissionDOC : uses
    BatchDOC ..> Output : creates
```

Sources: [UmiOCR-data/py_src/tag_pages/BatchDOC.py:15-231]()

## Document Processing

### Content Extraction Modes

The Document OCR system supports several extraction modes that determine how text is obtained from document pages:

| Mode | Description |
|------|-------------|
| mixed | Combines OCR on images with direct text extraction from the document |
| fullPage | Forces OCR on the entire page, ignoring any existing text |
| imageOnly | Only performs OCR on images found in the document |
| textOnly | Only extracts text already present in the document (no OCR) |

The extraction mode is selected through the configuration interface and affects how the document pages are processed:

```mermaid
flowchart TD
    Page["Document Page"] --> ExtMode{"Extraction Mode"}
    
    ExtMode -->|"fullPage"| RenderPage["Render Page as Image"] --> OCR["Apply OCR"]
    
    ExtMode -->|"mixed"| ExtractBlocks["Extract Page Blocks"]
    ExtractBlocks --> IsText{"Block Type?"}
    IsText -->|"Text"| ExtractText["Extract Text"]
    IsText -->|"Image"| ExtractImage["Extract Image"] --> OCR
    
    ExtMode -->|"imageOnly"| ExtractBlocks2["Extract Page Blocks"]
    ExtractBlocks2 --> FindImages["Find Image Blocks"] --> ExtractImage
    
    ExtMode -->|"textOnly"| ExtractBlocks3["Extract Page Blocks"]
    ExtractBlocks3 --> FindText["Find Text Blocks"] --> ExtractText
    
    ExtractText --> MergeResults["Merge Results"]
    OCR --> MergeResults
```

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:154-158](), [UmiOCR-data/py_src/mission/mission_doc.py:165-240](), [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml:45-54]()

### Document Page Processing

When processing a document page, the system:

1. Determines the extraction mode
2. For text blocks: Extracts text and bounding boxes
3. For image blocks: Extracts image data, resolves rotation, and applies OCR
4. Merges and orders results based on their position
5. Applies text post-processing

The function handles various edge cases including page rotation, image rotation, and text block arrangement.

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:150-339]()

### Handling Document Rotation

Documents often contain pages or elements with different rotations. The Document OCR system handles this by:

1. Detecting page rotation from its metadata (`page.rotation`)
2. Detecting image rotation within pages (`transform_to_rotation`)
3. Adjusting the coordinates of text blocks based on rotation
4. Rotating images before OCR processing to ensure accurate recognition

For text directly extracted from rotated documents, a rotation matrix is applied to ensure correct positioning:

```mermaid
flowchart TD
    CheckRot{"Page Rotated?"}
    CheckRot -->|"No"| DirectExtract["Extract Coordinates Directly"]
    CheckRot -->|"Yes"| GetRotMatrix["Get Rotation Matrix"]
    GetRotMatrix --> ApplyMatrix["Apply Matrix to Coordinates"]
    ApplyMatrix --> NormalizeCoord["Normalize Coordinates"]
    
    subgraph "Image Processing"
        CheckImgRot{"Image Rotated?"}
        CheckImgRot -->|"No"| DirectImg["Process Image Directly"]
        CheckImgRot -->|"Yes"| CalcRot["Calculate Absolute Rotation"]
        CalcRot --> RotateImg["Rotate Image"]
        RotateImg --> DirectImg
    end
```

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:48-66](), [UmiOCR-data/py_src/mission/mission_doc.py:190-226](), [UmiOCR-data/py_src/mission/mission_doc.py:250-271]()

## User Interface

### Batch Document UI

The Document OCR interface provides:

1. A file table for managing document queue
2. Password input for encrypted documents
3. Page range selection
4. OCR progress monitoring
5. Results display

```mermaid
flowchart TD
    subgraph "Batch Document UI"
        FilesTable["Files Table View"] --> DocCtrl["Document Controls"]
        DocCtrl --> CtrlPanel["Mission Control Panel"]
        CtrlPanel --> StartBtn["Start Processing"]
        CtrlPanel --> PauseBtn["Pause/Resume"]
        CtrlPanel --> StopBtn["Stop Processing"]
        FilesTable --> DocPreview["Document Preview"]
        
        subgraph "Results & Settings"
            ResultsTable["Results Table View"]
            ConfigPanel["Configuration Panel"]
        end
    end
    
    FilesTable --> |"Document Selected"| DocPreview
    StartBtn --> |"Start OCR"| BatchProcBackend["BatchDOC Backend"]
    BatchProcBackend --> |"Results"| ResultsTable
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOC.qml:25-312]()

### Document Preview

The document preview interface allows users to:

1. View document pages
2. Input passwords for encrypted documents
3. Set OCR page ranges
4. Define ignore areas for text recognition
5. Preview OCR results on document pages

```mermaid
flowchart TD
    DocPreview["Document Preview"] --> ImgViewer["Image Viewer"]
    DocPreview --> NavControls["Navigation Controls"]
    DocPreview --> PasswordInput["Password Input"]
    DocPreview --> PageRange["Page Range Settings"]
    DocPreview --> IgnoreArea["Ignore Area Controls"]
    
    NavControls --> |"Page Change"| PreviewConn["DocPreviewConnector"]
    PreviewConn --> |"Render Page"| ImgViewer
    PasswordInput --> |"Auth"| PreviewConn
    DocPreview --> |"OCR Preview"| PreviewConn
    PreviewConn --> |"OCR Results"| ImgViewer
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml:13-431](), [UmiOCR-data/py_src/mission/doc_preview_connector.py:19-114]()

### Configuration Options

The Document OCR system provides extensive configuration options:

| Category | Options |
|----------|---------|
| OCR Parameters | Engine selection, language, detection options |
| Text Post-processing | Text layout parsing, ignore areas |
| Document Processing | Extraction mode (mixed, fullPage, imageOnly, textOnly) |
| Task Settings | Recursive folder reading, output directory, file naming |
| Output Formats | PDF types (layered, text-only), text formats (txt, csv, jsonl) |

Sources: [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml:9-148]()

## Output Formats

### Layered PDF

Creates a searchable PDF that maintains the original document's appearance:

- Preserves the original document's images and layout
- Adds a transparent text layer for searchability
- Maintains document metadata and structure
- Optimizes output with font subsetting

```mermaid
flowchart TD
    OrigDoc["Original Document"] --> ConvertPDF["Convert to PDF if needed"]
    ConvertPDF --> ProcessPages["Process Each Page"]
    ProcessPages --> AddText["Add Transparent Text Layer"]
    AddText --> FontSubset["Create Font Subset"]
    FontSubset --> SavePDF["Save Layered PDF"]
```

Sources: [UmiOCR-data/py_src/ocr/output/output_pdf_layered.py:11-172]()

### Single-layer PDF

Creates a text-only PDF with recognized content:

- Creates a blank PDF with the same dimensions as the original
- Adds only the recognized text (no images)
- Preserves document metadata and structure
- Results in a smaller file size

```mermaid
flowchart TD
    OrigDoc["Original Document"] --> ExtractMeta["Extract Document Metadata"]
    ExtractMeta --> CreateBlank["Create Blank PDF"]
    CreateBlank --> CopyPages["Create Pages with Same Dimensions"]
    CopyPages --> AddText["Add Recognized Text"]
    AddText --> CopyTOC["Copy Table of Contents"]
    CopyTOC --> SavePDF["Save Text-only PDF"]
```

Sources: [UmiOCR-data/py_src/ocr/output/output_pdf_one_layer.py:9-43]()

### Text Formats

In addition to PDF formats, Document OCR supports text-based output formats:

| Format | Description |
|--------|-------------|
| txt | Standard text format with page information |
| p.txt | Plain text format with only recognized text |
| csv | Spreadsheet format for tabular data viewing in Excel |
| jsonl | Line-delimited JSON format for programmatic access |

Sources: [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/BatchDOCConfigs.qml:101-130]()

## Technical Workflow

### Document Task Execution Flow

The document task execution follows this sequence:

1. User adds documents to the batch queue (with optional password for encrypted docs)
2. Task parameters and page ranges are configured
3. `BatchDOC.msnDocs()` submits jobs to `MissionDOC`
4. For each document and page, `MissionDOC.msnTask()` processes content
5. OCR is performed as needed using `MissionOCR.addMissionWait()`
6. Results are sent to output generators
7. Callbacks inform UI of progress and completion

```mermaid
sequenceDiagram
    participant UI as BatchDOC UI
    participant Backend as BatchDOC Backend
    participant TaskMgr as MissionDOC
    participant OCR as MissionOCR
    participant Output as Output Formats
    
    UI->>Backend: addDocs(paths)
    Backend->>UI: Display in file table
    UI->>Backend: docStart()
    Backend->>TaskMgr: addMission(msnInfo, path, pageRange, password)
    
    loop For each page
        TaskMgr->>TaskMgr: msnTask(msnInfo, pno)
        TaskMgr->>OCR: addMissionWait(ocrArgd, imgs)
        OCR-->>TaskMgr: OCR results
        TaskMgr->>Backend: onGet(msnInfo, page, res)
        Backend->>Output: print(res)
        Backend->>UI: onDocGet(path, page, res)
    end
    
    TaskMgr->>Backend: onEnd(msnInfo, msg)
    Backend->>Output: onEnd()
    Backend->>UI: onDocEnd(path, msg, isAll)
    
    alt More documents in queue
        Backend->>Backend: _runNewDoc()
    else All complete
        Backend->>UI: Update UI - task complete
    end
```

Sources: [UmiOCR-data/py_src/tag_pages/BatchDOC.py:24-231](), [UmiOCR-data/py_src/mission/mission_doc.py:150-348]()

### Handling Encrypted Documents

The Document OCR system supports processing encrypted documents:

1. During document loading, the system checks if the document is encrypted
2. If encrypted, the user is prompted to enter a password
3. The password is validated before processing starts
4. If authentication fails, an error is returned and processing stops

This ensures secure handling of protected documents while allowing authorized processing.

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:88-93](), [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml:44-232]()

### Ignore Areas Functionality

The Document OCR system supports defining ignore areas to exclude portions of documents from recognition:

1. Users can define rectangular regions to ignore using the preview interface
2. Ignore areas can be applied to specific page ranges
3. The defined areas are stored in the configuration
4. During processing, text blocks within ignore areas are removed before post-processing

This is useful for excluding headers, footers, watermarks, or other irrelevant content from recognition.

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:130-144](), [UmiOCR-data/py_src/mission/mission_doc.py:316-322](), [UmiOCR-data/qt_res/qml/TabPages/BatchDOC/PreviewDoc.qml:180-416]()

## Integration with Other Systems

The Document OCR module integrates with several other Umi-OCR components:

1. **Mission System**: Uses `Mission` base class for task management
2. **OCR Engine**: Leverages `MissionOCR` for text recognition
3. **TBPU**: Applies `TextBlockPostProcessingUnit` for layout parsing
4. **Output System**: Connects with various output formats
5. **Configuration System**: Uses global and feature-specific settings

This modular design enables flexibility and maintains separation of concerns throughout the system.

Sources: [UmiOCR-data/py_src/mission/mission_doc.py:14-17](), [UmiOCR-data/py_src/mission/mission_doc.py:297-311](), [UmiOCR-data/py_src/tag_pages/BatchDOC.py:8-13]()

---

# Page: Text Block Post-Processing

# Text Block Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/ocr/tbpu/__init__.py](UmiOCR-data/py_src/ocr/tbpu/__init__.py)
- [UmiOCR-data/py_src/ocr/tbpu/ignore_area.py](UmiOCR-data/py_src/ocr/tbpu/ignore_area.py)
- [UmiOCR-data/py_src/ocr/tbpu/parser_multi_none.py](UmiOCR-data/py_src/ocr/tbpu/parser_multi_none.py)
- [UmiOCR-data/py_src/ocr/tbpu/tbpu.py](UmiOCR-data/py_src/ocr/tbpu/tbpu.py)
- [UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml](UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml)

</details>



## Purpose and Scope

The Text Block Post-Processing (TBPU) system in Umi-OCR is responsible for organizing raw OCR results into coherent, readable text. When the OCR engine processes an image, it produces a collection of "text blocks" - fragments of text with position information (bounding boxes). The TBPU system arranges these blocks in a logical reading order, determines appropriate line breaks, and formats text according to the document's layout structure. This page focuses on how text blocks are processed after OCR recognition but before final output formatting (for information about output formats, see [Output Formats](#5.2)).

## System Overview

```mermaid
flowchart TD
    subgraph "OCR Pipeline"
        OCREngine["OCR Engine"] --> TextBlocks["Raw Text Blocks"]
        TextBlocks --> TBPU["Text Block Post-Processing Unit"]
        TBPU --> FormattedText["Formatted Text"]
        FormattedText --> OutputFormatters["Output Formatters"]
    end
    
    subgraph "TBPU Components"
        ParserSelection["Parser Selection"] --> SelectedParser["Selected Parser Strategy"]
        IgnoreArea["Ignore Area Filter"] --> SelectedParser
        SelectedParser --> TextProcessing["Text Processing"]
    end

    TextBlocks -.-> ParserSelection
    SelectedParser -.-> FormattedText
```

Sources: [UmiOCR-data/py_src/ocr/tbpu/__init__.py](), [UmiOCR-data/py_src/ocr/tbpu/tbpu.py]()

## Input and Output Data Format

### Input: Raw Text Blocks
The TBPU receives text blocks from the OCR engine in the following format:

```
[
    {'box': [[29, 19], [172, 19], [172, 44], [29, 44]], 'score': 0.89, 'text': 'Text content 1'},
    {'box': [[29, 60], [161, 60], [161, 86], [29, 86]], 'score': 0.75, 'text': 'Text content 2'},
    ...
]
```

Where:
- `box`: Four coordinates representing the text block's bounding box
- `score`: OCR confidence score
- `text`: Recognized text content

### Output: Processed Text Blocks
The TBPU outputs the same text blocks, but:
1. Sorted in logical reading order
2. Enhanced with additional metadata, such as `end` markers for determining spaces and line breaks

Sources: [UmiOCR-data/py_src/ocr/tbpu/tbpu.py:9-22]()

## Parser Strategies

The TBPU system offers multiple parser strategies to handle different document layouts:

```mermaid
classDiagram
    class Tbpu {
        +tbpuName: string
        +run(textBlocks): list
    }
    
    Tbpu <|-- ParserNone
    Tbpu <|-- MultiPara
    Tbpu <|-- MultiLine
    Tbpu <|-- MultiNone
    Tbpu <|-- SinglePara
    Tbpu <|-- SingleLine
    Tbpu <|-- SingleNone
    Tbpu <|-- SingleCode
    Tbpu <|-- IgnoreArea
    
    class ParserNone {
        +run(textBlocks): list
    }
    
    class MultiPara {
        +run(textBlocks): list
    }
    
    class MultiLine {
        +run(textBlocks): list
    }
    
    class MultiNone {
        +gtree: GapTree
        +run(textBlocks): list
    }
    
    class SinglePara {
        +run(textBlocks): list
    }
    
    class SingleLine {
        +run(textBlocks): list
    }
    
    class SingleNone {
        +run(textBlocks): list
    }
    
    class SingleCode {
        +run(textBlocks): list
    }
    
    class IgnoreArea {
        +areaList: list
        +run(textBlocks): list
    }
```

Sources: [UmiOCR-data/py_src/ocr/tbpu/__init__.py:3-24](), [UmiOCR-data/py_src/ocr/tbpu/tbpu.py:9-22]()

### Available Parser Strategies

| Strategy ID | UI Display Name | Description |
|-------------|-----------------|-------------|
| `multi_para` | 多栏-按自然段换行 (Multi-column, paragraph breaks) | Arranges text in multiple columns with paragraph-based line breaks |
| `multi_line` | 多栏-总是换行 (Multi-column, always break lines) | Arranges text in multiple columns with line breaks after each text block |
| `multi_none` | 多栏-无换行 (Multi-column, no line breaks) | Arranges text in multiple columns without adding additional line breaks |
| `single_para` | 单栏-按自然段换行 (Single-column, paragraph breaks) | Arranges text in a single column with paragraph-based line breaks |
| `single_line` | 单栏-总是换行 (Single-column, always break lines) | Arranges text in a single column with line breaks after each text block |
| `single_none` | 单栏-无换行 (Single-column, no line breaks) | Arranges text in a single column without adding additional line breaks |
| `single_code` | 单栏-保留缩进 (Single-column, preserve indentation) | Arranges text in a single column, preserving indentation (useful for code) |
| `none` | 不做处理 (No processing) | Does not perform any processing on the text blocks |

Sources: [UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml:52-68]()

### Parser Selection

The parser strategy can be selected through the configuration UI:

```mermaid
flowchart TD
    User["User"] --> ConfigUI["Configuration UI"]
    ConfigUI --> ParseSelection["Parser Strategy Selection"]
    ParseSelection --> getParserFunc["getParser() function"]
    getParserFunc --> ParserInstance["Parser Instance"]
    ParserInstance --> TextProcessing["Text Processing"]
    
    subgraph "Configuration"
        ConfigUI
        ParseSelection
    end
    
    subgraph "Runtime"
        getParserFunc
        ParserInstance
        TextProcessing
    end
```

Sources: [UmiOCR-data/py_src/ocr/tbpu/__init__.py:27-32](), [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml:16-21](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml:17-31]()

## Processing Example: Multi-Column, No Line Breaks

The `multi_none` parser strategy illustrates how text blocks are processed:

```mermaid
sequenceDiagram
    participant OCR as "OCR Engine"
    participant TBPU as "MultiNone Parser"
    participant Output as "Output System"
    
    OCR->>TBPU: Raw text blocks
    Note over TBPU: Line preprocessing
    Note over TBPU: Normalize bounding boxes
    Note over TBPU: Construct gap tree
    Note over TBPU: Sort blocks by reading order
    Note over TBPU: Add end separators (space, newline)
    TBPU->>Output: Processed text blocks
```

The specific steps include:

1. **Line Preprocessing**: Normalizes bounding box coordinates
2. **Gap Tree Construction**: Uses spatial relationships to determine reading order
3. **End Separator Addition**: Adds appropriate separators between blocks based on context
4. **Cleanup**: Removes temporary fields added during processing

Sources: [UmiOCR-data/py_src/ocr/tbpu/parser_multi_none.py:9-29]()

## Ignore Area Functionality

The TBPU system supports excluding specific regions of an image from OCR processing using the "Ignore Area" feature:

```mermaid
flowchart TD
    OCR["OCR Engine"] --> RawBlocks["Raw Text Blocks"]
    RawBlocks --> IgnoreFilter["Ignore Area Filter"]
    IgnoreFilter --> FilteredBlocks["Filtered Text Blocks"]
    FilteredBlocks --> Parser["Parser Strategy"]
    Parser --> ProcessedBlocks["Processed Text Blocks"]
    
    IgnoreAreas["Ignore Area List"] --> IgnoreFilter
    Config["User Configuration"] --> IgnoreAreas
```

When ignore areas are specified:

1. The `IgnoreArea` processor checks each text block's bounding box
2. Any text block that falls within an ignore area is removed from the results
3. The remaining text blocks are processed normally by the selected parser strategy

Sources: [UmiOCR-data/py_src/ocr/tbpu/ignore_area.py:6-32](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml:22-31]()

## Configuration Interface

Text Block Post-Processing options are exposed in the configuration UI for OCR features:

| Feature | Configuration Path |
|---------|-------------------|
| Screenshot OCR | OCR文本后处理 → 排版解析方案 |
| Batch OCR | OCR文本后处理 → 排版解析方案 + 忽略区域 |

For Batch OCR, an additional "Ignore Area" button allows users to configure regions to exclude from OCR processing.

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml:16-21](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml:17-31]()

## Integration with the OCR Pipeline

The TBPU system is integrated into the OCR pipeline between the OCR engine and the output formatters:

```mermaid
flowchart LR
    Input["Input Source"] --> OCREngine["OCR Engine"] 
    OCREngine --> TBPU["Text Block Post-Processing"]
    TBPU --> OutputFormatter["Output Formatter"]
    OutputFormatter --> Result["Final Result"]
    
    Config["User Configuration"] --> OCREngine
    Config --> TBPU
    Config --> OutputFormatter
```

This integration ensures that OCR results are properly formatted according to the document structure before being presented to the user or saved to a file.

Sources: [UmiOCR-data/py_src/ocr/tbpu/__init__.py](), [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOcrConfigs.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCRConfigs.qml]()

## Developer Extension

To create a new parser strategy:

1. Create a new class that inherits from the `Tbpu` base class
2. Implement the `run` method to process text blocks
3. Add the new parser to the `Parser` dictionary in `__init__.py`
4. Update the UI configuration options to include the new parser

Sources: [UmiOCR-data/py_src/ocr/tbpu/tbpu.py:9-22](), [UmiOCR-data/py_src/ocr/tbpu/__init__.py:14-24](), [UmiOCR-data/qt_res/qml/Configs/UtilsConfigDicts.qml:52-68]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/main.py](UmiOCR-data/main.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or extend the Umi-OCR project. It covers the architecture, development environment setup, extension mechanisms, and best practices for working with the codebase. The guide focuses on technical aspects of the software's implementation rather than end-user functionality.

For information about using the application as an end-user, see [Overview](#1). For details about specific features like the HTTP API or CLI, refer to [User Interfaces](#3).

## Development Environment Setup

### Prerequisites

To develop for Umi-OCR, you'll need:

- Python 3.7 or higher
- Git
- Knowledge of Qt/QML (for GUI components)
- OCR engine requirements (depending on which plugins you're working with)

### Setting Up the Development Environment

1. Clone the main repository:
   ```bash
   git clone https://github.com/hiroi-sora/Umi-OCR.git
   ```

2. Follow platform-specific setup instructions:
   - For Windows: https://github.com/hiroi-sora/Umi-OCR_runtime_windows
   - For Linux: https://github.com/hiroi-sora/Umi-OCR_runtime_linux

3. Install development dependencies according to the runtime instructions.

Sources: [README.md:295-300]()

## Project Structure

Umi-OCR is organized into several repositories that work together:

- **Main Repository**: Contains the core application code, UI, and business logic
- **Plugins Repository**: Contains OCR engine plugins and extensions
- **Runtime Libraries**: Platform-specific runtime environments

```
Umi-OCR/
├─ UmiOCR-data/          # Main application directory
│  ├─ main.py            # Entry point for Windows runtime
│  ├─ version.py         # Version information
│  ├─ qt_res/            # Qt resources (icons, QML)
│  ├─ py_src/            # Python source code
│  ├─ plugins/           # OCR engine plugins
│  └─ i18n/              # Translation files
```

Sources: [README.md:257-284](), [.gitignore:20-39]()

## Architecture Overview

### High-Level Architecture

The diagram below shows the high-level architecture of Umi-OCR:

```mermaid
flowchart TD
    subgraph "UI Layer"
        QML["QML Interface"]
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "Core Layer"
        Mission["Mission System"]
        Config["Configuration System"]
        I18n["Internationalization"]
    end
    
    subgraph "OCR Layer"
        OCREngine["OCR Engine"]
        TBPU["Text Block Post-Processing"]
        QRProcessor["QR Code Processor"]
    end
    
    QML --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    Mission --> OCREngine
    Mission --> QRProcessor
    OCREngine --> TBPU
    
    Config --> Mission
    Config --> OCREngine
    Config --> TBPU
    
    I18n --> QML
    I18n --> CLI
    I18n --> HTTP
```

The architecture is modular, with clear separation between the UI, core business logic, and OCR processing components. This allows for extensibility and the ability to use different interfaces to access the same core functionality.

Sources: [README.md:257-265]()

### Key Subsystems

#### Mission System

The Mission System is responsible for task management, handling asynchronous OCR operations, and coordinating between the UI and OCR engines.

```mermaid
flowchart LR
    subgraph "Mission System"
        MissionBase["Mission Base Class"]
        MissionOCR["Mission OCR"]
        MissionDOC["Mission Document OCR"]
        MissionQR["Mission QR Code"]
    end
    
    subgraph "Task Management"
        TaskQueue["Task Queue"]
        WorkerPool["Worker Pool"]
        Callbacks["Callback System"]
    end
    
    subgraph "UI Interfaces"
        ProgressUpdate["Progress Updates"]
        ResultsView["Results View"]
    end
    
    MissionBase --> TaskQueue
    MissionBase --> WorkerPool
    MissionBase --> Callbacks
    
    MissionOCR --> MissionBase
    MissionDOC --> MissionBase
    MissionQR --> MissionBase
    
    TaskQueue --> ProgressUpdate
    Callbacks --> ResultsView
```

The Mission System allows different OCR tasks to be processed asynchronously, with status updates reflected in the UI.

Sources: [README.md:186-190]()

#### OCR Processing Pipeline

The OCR Processing Pipeline handles the flow of data from input sources through recognition to output formats:

```mermaid
flowchart LR
    subgraph "Input Sources"
        Screenshot["Screenshot Capture"]
        ImageFiles["Image Files"]
        PDFDoc["PDF Documents"]
        QRImage["QR Code Images"]
    end
    
    subgraph "Processing"
        ImagePrep["Image Preprocessing"]
        OCREngine["OCR Engine"]
        TextPostProc["Text Post-Processing"]
        RegionIgnore["Region Ignoring"]
    end
    
    subgraph "Output"
        TextOutput["Text Output"]
        JSONOutput["JSON Output"]
        MDOutput["Markdown Output"]
        CSVOutput["CSV Output"]
        PDFOutput["PDF Output"]
    end
    
    Screenshot --> ImagePrep
    ImageFiles --> ImagePrep
    PDFDoc --> ImagePrep
    QRImage --> OCREngine
    
    ImagePrep --> OCREngine
    RegionIgnore --> OCREngine
    OCREngine --> TextPostProc
    
    TextPostProc --> TextOutput
    TextPostProc --> JSONOutput
    TextPostProc --> MDOutput
    TextPostProc --> CSVOutput
    TextPostProc --> PDFOutput
```

The pipeline is flexible and configurable, allowing for different processing paths depending on the input type and desired output format.

Sources: [README.md:162-166](), [README.md:192-201]()

## Extension Mechanisms

### Plugin System

Umi-OCR supports a plugin architecture primarily for OCR engines. The plugins repository contains various OCR engine implementations.

To implement a new OCR engine plugin:

1. Create a new directory in the plugins folder
2. Implement the required interface methods
3. Register the plugin with the main application

Key plugin-related files and directories:
- `UmiOCR-data/plugins/`: Main plugins directory
- Plugin interface specifications in core codebase

Sources: [README.md:287-290]()

### Adding New Features

To add new features to Umi-OCR:

1. Identify the appropriate layer for your feature (UI, Core, OCR)
2. Implement the feature following the existing architecture patterns
3. Update configuration system if needed
4. Add internationalization support
5. Create tests for your feature

For UI extensions, work primarily in the QML files in `qt_res/`. For backend features, extend the Python classes in `py_src/`.

## Building and Packaging

### Building from Source

Umi-OCR uses different build processes for Windows and Linux.

For Windows:
1. Set up the Windows runtime environment
2. Run the build script
3. Package the application with dependencies

For Linux:
1. Set up the Linux runtime environment
2. Run the build script
3. Package as appropriate for your distribution

Refer to the platform-specific runtime repositories for detailed instructions.

Sources: [README.md:295-300]()

### Running in Development Mode

During development, you can run Umi-OCR directly from source:

1. Navigate to the UmiOCR-data directory
2. Run `python main.py` to start the application

This launches the application using your development environment, allowing you to test changes without building a full package.

Sources: [main.py:123-156]()

## Integration and APIs

### Command Line Interface

Umi-OCR provides a command-line interface for scripting and automation. The CLI supports various OCR operations and options.

For full documentation on the CLI, refer to `docs/README_CLI.md`.

### HTTP API

The HTTP API allows other applications to integrate with Umi-OCR. It provides endpoints for OCR operations and configuration.

Key HTTP API features:
- RESTful API design
- JSON request/response format
- Status and progress monitoring endpoints

For detailed API documentation, refer to `docs/http/README.md`.

Sources: [README.md:249-252]()

## Internationalization (i18n)

Umi-OCR supports multiple languages through its internationalization system.

```mermaid
flowchart TD
    subgraph "i18n System"
        TranslationFiles["Translation Files"]
        LanguageDetector["Language Detector"]
        TranslationLoader["Translation Loader"]
    end
    
    subgraph "Application"
        UITexts["UI Text Elements"]
        MessageBoxes["Message Boxes"]
        CLIMessages["CLI Messages"]
        HTTPResponses["HTTP Responses"]
    end
    
    SystemLocale["System Locale"] --> LanguageDetector
    UserSelection["User Language Selection"] --> LanguageDetector
    
    LanguageDetector --> TranslationLoader
    TranslationFiles --> TranslationLoader
    
    TranslationLoader --> UITexts
    TranslationLoader --> MessageBoxes
    TranslationLoader --> CLIMessages
    TranslationLoader --> HTTPResponses
```

To add support for a new language:
1. Create a new translation file in `UmiOCR-data/i18n/`
2. Use the Weblate platform to contribute translations: https://hosted.weblate.org/engage/umi-ocr/

Sources: [README.md:304-329]()

## Contribution Guidelines

When contributing to Umi-OCR:

1. Fork the repository and create a feature branch
2. Follow the existing code style and architecture
3. Add appropriate documentation and comments
4. Include translations for any user-facing text
5. Test your changes thoroughly
6. Submit a pull request with a clear description of the changes

## Debugging and Troubleshooting

### Logging

Umi-OCR includes a logging system for debugging. Key files:
- `py_src/imports/umi_log.py`: Logger implementation

### Common Development Issues

1. **QML Loading Issues**: Ensure Qt resources are correctly registered
2. **Plugin Loading Failures**: Check that plugins conform to the expected interface
3. **Path Issues**: Be mindful of platform-specific path handling

## Additional Resources

- [Main Repository](https://github.com/hiroi-sora/Umi-OCR)
- [Plugin Repository](https://github.com/hiroi-sora/Umi-OCR_plugins)
- [Windows Runtime](https://github.com/hiroi-sora/Umi-OCR_runtime_windows)
- [Linux Runtime](https://github.com/hiroi-sora/Umi-OCR_runtime_linux)

For more specific development topics, refer to:
- [Plugin System](#6.1) for creating OCR engine plugins
- [Building and Deploying](#6.2) for platform-specific build instructions

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/py_src/mission/mission.py](UmiOCR-data/py_src/mission/mission.py)
- [UmiOCR-data/py_src/mission/mission_ocr.py](UmiOCR-data/py_src/mission/mission_ocr.py)
- [UmiOCR-data/py_src/server/doc_server.py](UmiOCR-data/py_src/server/doc_server.py)
- [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py](UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py)
- [UmiOCR-data/py_src/utils/thread_pool.py](UmiOCR-data/py_src/utils/thread_pool.py)
- [UmiOCR-data/py_src/utils/utils.py](UmiOCR-data/py_src/utils/utils.py)

</details>



The Plugin System in Umi-OCR provides an extensible architecture for integrating different OCR engines and processing capabilities. This document explains how plugins are structured, loaded, and used within the application. For information about specific OCR features, see [OCR Features](#4).

## Overview

Umi-OCR uses a plugin-based architecture to support multiple OCR engines and allow for easy extensibility. The plugin system primarily focuses on OCR engine integration, enabling users to switch between different recognition technologies based on their needs.

Key features of the plugin system:
- Support for multiple OCR engines (like PaddleOCR and RapidOCR)
- Standard interface for all OCR plugins
- Dynamic loading and switching between plugins
- Integration with the Mission System for task management

Sources: [README.md:286-289](), [UmiOCR-data/py_src/mission/mission_ocr.py:16-17]()

## Plugin System Architecture

```mermaid
flowchart TB
    subgraph "Plugin System"
        PluginRepo["Plugin Repository"]
        PluginInterface["OCR Plugin Interface"]
        PluginLoader["Plugin Loader"]
    end
    
    subgraph "Core Systems"
        MissionSystem["Mission System"]
        ConfigSystem["Configuration System"]
        TBPU["Text Block Post-Processing"]
    end
    
    subgraph "OCR Plugins"
        PaddleOCR["PaddleOCR-json Plugin"]
        RapidOCR["RapidOCR-json Plugin"]
        OtherPlugins["Other OCR Plugins..."]
    end
    
    subgraph "User Interface"
        UISettings["Global Settings Page"]
        UIChangePlugin["Switch OCR Engine"]
    end
    
    PluginRepo --> PluginLoader
    PluginLoader --> PluginInterface
    
    PaddleOCR --> PluginInterface
    RapidOCR --> PluginInterface
    OtherPlugins --> PluginInterface
    
    PluginInterface --> MissionSystem
    MissionSystem --> TBPU
    
    UISettings --> UIChangePlugin
    UIChangePlugin --> ConfigSystem
    ConfigSystem --> PluginLoader
```

Sources: [README.md:258-263](), [UmiOCR-data/py_src/mission/mission_ocr.py:124-141]()

## Plugin Integration with Mission System

The Mission System in Umi-OCR provides the task management framework that plugins integrate with. OCR plugins are loaded and managed by the `MissionOCR` class, which handles task queuing, execution, and results processing.

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant MissionOCR as "MissionOCR"
    participant API as "OCR API"
    participant Plugin as "OCR Plugin"
    participant TBPU as "Text Post-Processing"
    
    UI->>MissionOCR: setApi(apiKey, info)
    MissionOCR->>MissionOCR: _apiKey = apiKey
    MissionOCR->>API: getApiOcr(apiKey, info)
    API->>Plugin: load and initialize
    Plugin-->>API: return plugin instance
    API-->>MissionOCR: return API object
    MissionOCR->>MissionOCR: _api = result
    
    UI->>MissionOCR: addMissionList(msnInfo, msnList)
    MissionOCR->>MissionOCR: Initialize TBPU
    MissionOCR->>MissionOCR: Validate tasks
    MissionOCR->>MissionOCR: Call parent addMissionList
    
    Note over MissionOCR: Task execution starts
    MissionOCR->>Plugin: start(params)
    Plugin-->>MissionOCR: return status
    
    MissionOCR->>Plugin: runPath/runBytes/runBase64
    Plugin-->>MissionOCR: return OCR results
    MissionOCR->>TBPU: Process results
    TBPU-->>MissionOCR: return processed text
    MissionOCR-->>UI: Return final results
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:33-162](), [UmiOCR-data/py_src/mission/mission.py:33-43]()

## Plugin Loading and Selection

OCR plugins are loaded through the OCR API system and can be changed via the application settings. The `MissionOCR.setApi()` method handles switching between different OCR engines.

### Loading Process

1. User selects an OCR engine in the Global Settings page
2. The Configuration System stores this preference
3. When an OCR task is initiated, `MissionOCR.setApi()` is called with the selected engine key
4. The engine API object is retrieved using `getApiOcr(apiKey, info)`
5. The plugin is initialized with the provided configuration parameters
6. The `_api` reference in `MissionOCR` is updated to point to the new engine

### Plugin Selection Code Flow

```mermaid
flowchart TD
    Start["User selects new OCR engine"]
    GetAPI["getApiOcr(apiKey, info)"]
    CheckSuccess["Check if API loaded successfully"]
    SetAPI["_api = res, _apiKey = apiKey"]
    ReturnSuccess["Return '[Success]'"]
    ReturnError["Return error message"]
    
    Start --> |"MissionOCR.setApi(apiKey, info)"| GetAPI
    GetAPI --> CheckSuccess
    CheckSuccess -->|"Success"| SetAPI --> ReturnSuccess
    CheckSuccess -->|"Failure"| ReturnError
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:124-141]()

## Plugin Execution Flow

When OCR tasks are submitted, they follow a standard flow through the Mission System and the selected OCR plugin.

### OCR Task Execution

1. A task list is submitted to `MissionOCR.addMissionList()`
2. The Mission System processes tasks asynchronously
3. For each task, `msnPreTask()` calls the plugin's `start()` method with configuration parameters
4. Then `msnTask()` calls the appropriate plugin method (runPath, runBytes, or runBase64)
5. Results are post-processed using the Text Block Post-Processing Unit (TBPU)
6. Processed results are returned to the callback functions

```mermaid
flowchart TB
    subgraph "Task Submission"
        Submit["Submit OCR Task"]
        AddMission["MissionOCR.addMissionList()"]
        Validate["Validate Tasks"]
    end
    
    subgraph "Mission Processing"
        StartMsns["_startMsns()"]
        TaskRun["_taskRun() in Thread"]
        PreTask["msnPreTask()"]
        Task["msnTask()"]
    end
    
    subgraph "Plugin Execution"
        APIStart["_api.start(startInfo)"]
        APIRun["_api.runPath/runBytes/runBase64"]
        TBPUProcess["TBPU Processing"]
    end
    
    subgraph "Results"
        OnGet["onGet Callback"]
        OnEnd["onEnd Callback"]
    end
    
    Submit --> AddMission --> Validate --> StartMsns
    StartMsns --> TaskRun
    TaskRun --> PreTask --> APIStart
    TaskRun --> Task --> APIRun --> TBPUProcess
    TBPUProcess --> OnGet --> OnEnd
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:67-114](), [UmiOCR-data/py_src/mission/mission.py:190-266]()

## Plugin Interface Requirements

OCR plugins must adhere to a standard interface to integrate with the Umi-OCR system. This interface is not explicitly defined in the provided code, but based on usage patterns, we can infer the required methods:

| Method | Description | Parameters | Return Value |
|--------|-------------|------------|--------------|
| `start` | Initialize the OCR engine with parameters | Dictionary of configuration parameters | Status message (success or error) |
| `runPath` | Process an image file | File path string | Dictionary with OCR results |
| `runBytes` | Process image from bytes | Bytes object | Dictionary with OCR results |
| `runBase64` | Process image from base64 string | Base64 string | Dictionary with OCR results |
| `stop` | Clean up and release resources | None | None |

The result dictionary should have the following structure:
```
{
    "code": 100,       # Status code (100 = success)
    "data": [          # Array of text blocks
        {
            "text": "...",  # Recognized text
            "score": 0.99,  # Confidence score
            "box": [x1,y1,x2,y2,...] # Bounding box coordinates
        },
        ...
    ]
}
```

Sources: [UmiOCR-data/py_src/mission/mission_ocr.py:82-94]()

## Available Plugins

Umi-OCR ships with support for several OCR engine plugins:

1. **PaddleOCR-json**: Based on Baidu's PaddleOCR engine, provides high-quality recognition
2. **RapidOCR-json**: A lightweight OCR engine with good compatibility

Additional plugins can be imported from the [Umi-OCR plugins repository](https://github.com/hiroi-sora/Umi-OCR_plugins).

Sources: [README.md:288-289](), [README.md:126-127]()

## Using Plugins in UI

Users can switch between available OCR plugins through the Global Settings page in the UI. The application remembers the selected plugin and uses it for all OCR operations until changed.

### Managing Plugin Configuration

Each OCR plugin can have its own configuration parameters. These are accessed and modified through the Global Settings interface:

1. Navigate to the Global Settings page
2. Find the OCR Engine section
3. Select the desired OCR engine
4. Configure engine-specific parameters

The configuration system automatically handles the loading and saving of plugin-specific settings.

Sources: [README.md:246](), [UmiOCR-data/py_src/mission/mission_ocr.py:157-162]()

## Integration with Screenshot OCR

The Screenshot OCR page integrates with the plugin system to provide real-time text recognition from screenshots. When a screenshot is captured, it's processed through the currently selected OCR plugin.

```mermaid
flowchart LR
    subgraph "Screenshot OCR"
        Capture["Screenshot Capture"]
        ImgID["Image ID"]
        OCRImgID["ocrImgID() Method"]
    end
    
    subgraph "Mission OCR"
        MsnImage["_msnImage()"]
        MsnMethod["_msn()"]
        AddMissionList["MissionOCR.addMissionList()"]
    end
    
    subgraph "Plugin Execution"
        PluginProcess["Selected OCR Plugin"]
        Results["OCR Results"]
    end
    
    Capture --> ImgID --> OCRImgID
    OCRImgID --> MsnImage --> MsnMethod --> AddMissionList
    AddMissionList --> PluginProcess --> Results
    Results --> |"Callback"| OCRImgID
```

Sources: [UmiOCR-data/py_src/tag_pages/ScreenshotOCR.py:27-125]()

## Creating New Plugins

While the exact plugin creation process is not fully documented in the provided code, new OCR plugins would need to:

1. Implement the standard OCR plugin interface
2. Provide the necessary OCR functionality (text recognition, bounding boxes, confidence scores)
3. Handle initialization and cleanup properly
4. Be placed in the appropriate plugins directory

For more detailed information on creating plugins, refer to the [Umi-OCR plugin repository](https://github.com/hiroi-sora/Umi-OCR_plugins).

## Conclusion

The plugin system in Umi-OCR provides a flexible architecture for integrating different OCR engines. By standardizing the interface and handling task management through the Mission System, Umi-OCR can support a variety of recognition technologies while maintaining a consistent user experience.

The system is designed to be extensible, allowing developers to add new OCR capabilities by creating plugins that conform to the standard interface. Users can easily switch between different OCR engines based on their needs for accuracy, speed, or language support.

---

# Page: Building and Deploying

# Building and Deploying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/main.py](UmiOCR-data/main.py)

</details>



This page provides detailed instructions for building Umi-OCR from source code and deploying the application. For information about installing pre-built releases, please refer to the [Overview](#1) section of the documentation.

## Project Structure and Repository Organization

Umi-OCR is distributed across multiple repositories that work together to form the complete application:

```mermaid
graph TD
    MainRepo["Main Repository<br>(Core Code)"]
    PluginsRepo["Plugins Repository<br>(OCR Engines)"]
    WindowsRuntime["Windows Runtime<br>(Build Environment)"]
    LinuxRuntime["Linux Runtime<br>(Build Environment)"]
    
    MainRepo --- PluginsRepo
    MainRepo --- WindowsRuntime
    MainRepo --- LinuxRuntime
```

- **Main Repository**: Contains the core Python code, UI resources, and application logic
- **Plugins Repository**: Contains OCR engines and other plugins
- **Windows Runtime**: Contains Windows-specific build environment and instructions
- **Linux Runtime**: Contains Linux-specific build environment and instructions

Sources: [README.md:257-264]()

The final structure of a built Umi-OCR application looks like this:

```
Umi-OCR/
├─ Umi-OCR.exe (Windows) or umi-ocr.sh (Linux)
└─ UmiOCR-data/
   ├─ main.py (Entry point)
   ├─ version.py
   ├─ qt_res/ (QML UI resources)
   ├─ py_src/ (Python source code)
   ├─ plugins/ (OCR engine plugins)
   ├─ i18n/ (Translation files)
   ├─ site-packages/ (Python dependencies)
   └─ lib/ (Native libraries)
```

Sources: [README.md:266-284](), [.gitignore:20-38]()

## Build Process Overview

The build process follows these general steps, though specific implementations differ between Windows and Linux:

```mermaid
flowchart TD
    A["Clone Repositories"] --> B["Set Up Build Environment"]
    B --> C["Install Dependencies"]
    C --> D["Build Application"]
    D --> E["Package for Distribution"]
    E --> F["Test Package"]
```

Sources: [README.md:295-301]()

## Building for Windows

### Prerequisites

For building on Windows, you need:
- Python 3.7 or higher
- PySide2 (Qt for Python)
- Git for version control
- 7-Zip for packaging

### Build Steps

1. Clone the required repositories:
   ```bash
   git clone https://github.com/hiroi-sora/Umi-OCR.git
   git clone https://github.com/hiroi-sora/Umi-OCR_runtime_windows.git
   ```

2. Follow the detailed instructions in the Windows runtime repository:
   - Set up the Python environment
   - Install required dependencies
   - Build the application using PyStand (customized version)
   - Package the application with all dependencies

The Windows build uses a customized version of PyStand to create a standalone executable that includes all the necessary dependencies.

Sources: [README.md:299](), [UmiOCR-data/main.py:32-49]()

## Building for Linux

### Prerequisites

For building on Linux, you need:
- Python 3.7 or higher
- PySide2 (Qt for Python)
- Git for version control
- Various system libraries for Qt and imaging

### Build Steps

1. Clone the required repositories:
   ```bash
   git clone https://github.com/hiroi-sora/Umi-OCR.git
   git clone https://github.com/hiroi-sora/Umi-OCR_runtime_linux.git
   ```

2. Follow the detailed instructions in the Linux runtime repository:
   - Set up the Python environment
   - Install required dependencies
   - Build the application
   - Package the application with all dependencies

Sources: [README.md:300]()

## Runtime Environment Initialization

The runtime environment is initialized by `main.py`, which serves as the entry point for the application. This file handles critical initialization tasks:

```mermaid
sequenceDiagram
    participant Executable as "Umi-OCR.exe/umi-ocr.sh"
    participant MainPy as "main.py"
    participant Environment as "Python Environment"
    participant Application as "Application (py_src.run)"
    
    Executable->>MainPy: Launch
    MainPy->>MainPy: Set up error handling (MessageBox)
    MainPy->>MainPy: Redirect stdout/stderr
    MainPy->>MainPy: Configure working directory
    MainPy->>Environment: Add Python library paths
    MainPy->>Environment: Set Qt plugin paths
    MainPy->>Application: Import and run application
    Application->>Application: Start UI and services
```

Key initialization steps from `main.py`:

1. Error handling setup through a custom MessageBox function
2. Console output redirection
3. Working directory configuration
4. Python and Qt library paths setup
5. Application launch

Sources: [UmiOCR-data/main.py:91-121]()

## Packaging for Distribution

### Windows Packages

For Windows, Umi-OCR is distributed in two formats:
- A `.7z` compressed archive
- A self-extracting `.7z.exe` package (for users without compression software installed)

### Linux Packages

For Linux, Umi-OCR is distributed as:
- A `.7z` archive or tarball
- A shell script for execution

The README notes:
> The software release package is available in `.7z` compressed format or as a self-extracting `.7z.exe` package. The self-extracting package can be used to extract files on a computer without compression software installed.

Sources: [README.md:133-134]()

## Deployment Methods

### Manual Installation

No formal installation is required for Umi-OCR:
1. Extract the archive
2. Run the executable (`Umi-OCR.exe`) on Windows or script (`umi-ocr.sh`) on Linux

As noted in the README:
> This software does not require installation. After extraction, simply click on `Umi-OCR.exe` to start the program.

Sources: [README.md:136]()

### Scoop Installation (Windows)

Umi-OCR can be installed using the Scoop package manager:

```bash
# Add the extras bucket
scoop bucket add extras

# Option 1: Install with Rapid-OCR engine (better compatibility)
scoop install extras/umi-ocr

# Option 2: Install with Paddle-OCR engine (slightly faster)
scoop install extras/umi-ocr-paddle
```

Note: The documentation warns not to install both versions simultaneously, as shortcuts may be overwritten.

Sources: [README.md:106-127](), [README_en.md:89-111]()

### Plugin Management

After installation, you can import additional OCR engine plugins from the plugins repository to switch between different engines. This allows flexibility in choosing the OCR engine based on your specific requirements.

Sources: [README.md:126-127]()

## Multi-Platform Considerations

### Windows 7 Compatibility

Umi-OCR is designed to be compatible with Windows 7 x64 and above. The build process ensures this compatibility is maintained.

### Linux Support

The application supports Linux x64 platforms. The build process for Linux is adapted to account for platform-specific requirements.

Sources: [README.md:67-68]()

## Troubleshooting

### Common Build Issues

- **Missing dependencies**: Ensure all required packages are installed
- **Build failures**: Check the build logs for specific errors
- **Python version issues**: Verify you're using a compatible Python version

### Runtime Issues

If the application fails to start or encounters errors during runtime, the `main.py` file implements a robust error reporting mechanism that:
1. Logs detailed error information
2. Displays an error message to the user
3. Provides information on where to find the log file

Sources: [UmiOCR-data/main.py:59-85](), [UmiOCR-data/main.py:124-156]()

### Getting Help

If you encounter issues:
1. Check the GitHub issues for similar problems
2. Submit a new issue with detailed information about your problem

## Development and Contribution

If you're interested in contributing to Umi-OCR development, please refer to the [Plugin System](#6.1) documentation for information on extending functionality through plugins.

When submitting changes or improvements to the build system, ensure they maintain compatibility with both Windows and Linux platforms.

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGE_LOG.md](CHANGE_LOG.md)
- [UmiOCR-data/about.json](UmiOCR-data/about.json)
- [UmiOCR-data/py_src/imports/umi_about.py](UmiOCR-data/py_src/imports/umi_about.py)
- [UmiOCR-data/py_src/run.py](UmiOCR-data/py_src/run.py)
- [UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png](UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png)
- [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml](UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml)
- [UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml](UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml)
- [docs/README_CLI.md](docs/README_CLI.md)
- [docs/http/api_doc.md](docs/http/api_doc.md)

</details>



This page documents the evolution of Umi-OCR through its different versions, highlighting key features, improvements, and platform support added in each release. For information about building and deploying your own version, see [Building and Deploying](#6.2).

## Version Overview

Umi-OCR follows semantic versioning with the format `major.minor.patch[-prerelease.number]`. The project has evolved through two major version series:

- **Version 2.x (Current)**: Modern modular architecture with expanded capabilities
- **Version 1.x (Legacy)**: Initial release series with core OCR functionality

The project started in March 2022 with version 1.0.0 and has continuously expanded its features and platform support since then.

Sources: [CHANGE_LOG.md:1-334](UmiOCR-data/about.json:1-149), [UmiOCR-data/py_src/imports/umi_about.py:55-113]()

## Version Timeline

```mermaid
timeline
    title "Umi-OCR Version Timeline"
    
    section 2.x Series
        2024-03-26 : v2.1.5 : Logging system<br>Flexible UI layouts<br>Russian and Tamil localization
        2024-01-15 : v2.0.2 : UI and output refinements
        2023-12-08 : v2.0.1 : Redesigned HTTP API<br>Enhanced CLI
        2023-11-19 : v2.0.0 : Complete architecture redesign<br>Plugin system
    
    section 1.x Series
        2023-10-10 : v1.3.7 : Win7 x64 support
        2023-06-20 : v1.3.5 : External tool integration
        2023-04-26 : v1.3.4 : Screenshot preview<br>1-year anniversary
        2023-03-19 : v1.3.3 : Command-line mode
        2022-09-29 : v1.3.0 : Screen capture<br>System tray<br>Text processing
        2022-03-28 : v1.0.0 : Initial release
```

Sources: [CHANGE_LOG.md:233-334](), [CHANGE_LOG.md:127-232]()

## Version Relationship Structure

```mermaid
graph TD
    subgraph "Versioning"
        v2["Version 2.x"]
        v1["Version 1.x"]
        
        v2 --> v21["v2.1.x Series"]
        v2 --> v20["v2.0.x Series"]
        
        v21 --> v215["v2.1.5 (current)"]
        v21 --> v214["v2.1.4"]
        v21 --> v213["v2.1.3"]
        v21 --> v212["v2.1.2"]
        v21 --> v211["v2.1.1"]
        v21 --> v210["v2.1.0"]
        
        v20 --> v202["v2.0.2"]
        v20 --> v201["v2.0.1"]
        v20 --> v200["v2.0.0"]
        
        v1 --> v13["v1.3.x Series"]
        v13 --> v137["v1.3.7"]
        v13 --> v136["v1.3.6"]
        v13 --> v135["v1.3.5"]
        v13 --> v134["v1.3.4"]
        v13 --> v133["v1.3.3"]
        v13 --> v132["v1.3.2"]
        v13 --> v131["v1.3.1"]
        v13 --> v130["v1.3.0"]
        
        v1 --> v10["v1.0.0 (Initial)"]
    end
```

Sources: [CHANGE_LOG.md:21-232]()

## Major Versions and Key Features

### Version 2.1.x Series

#### v2.1.5 (March 2025)

The latest release with significant enhancements:

- **Logging system**: Runtime logs viewable in command-line and saved to `UmiOCR-data/logs`
- **Flexible UI layouts**: Most tabs can manually switch between left/right and top/bottom dual-column modes
- **Keyboard shortcuts**: Added Esc key to hide main window
- **QR code improvements**: Auto-refresh when parameters are changed
- **Command-line**: Added `--reload` command to reload configuration files
- **Bug fixes**: PDF document processing improvements and UI refinements
- **Third-party dependencies**: Updated Windows version libraries
- **Internationalization**: Added Russian and Tamil language support

Sources: [CHANGE_LOG.md:23-41]()

#### v2.1.4 (August 2024)

- Fixed engine output issues
- Added Portuguese language support
- PaddleOCR plugin improvements including memory usage optimization
- Linux version compatibility improvements

Sources: [CHANGE_LOG.md:44-58]()

#### v2.1.3 (July 2024)

A significant release for platform expansion:

- **Linux support**: First version with Linux platform compatibility
- **Docker deployment**: Added support for containerized deployment
- **HTTP document recognition API**: Extended the API for document processing
- **Bug fixes and optimizations**: Improved document processing and layout parsing

Sources: [CHANGE_LOG.md:59-68]()

#### v2.1.2 (June 2024)

- **Task management**: Added pause/resume for batch tasks
- **Document features**: Support for single-layer plain text PDF output
- **HTTP API enhancements**: Added ignored region parameters and QR code preprocessing
- **Command-line improvements**: Added automatic screenshot with specified screen area
- **Performance improvements**: Better handling of large document batches

Sources: [CHANGE_LOG.md:69-82]()

#### v2.1.1 (March 2024)

- **Document processing**: Added page range controls for ignored areas
- **Command-line improvements**: Support for multiple input paths
- **New interfaces**: QR code recognition and generation via CLI and HTTP API
- **UI improvements**: Optimized fold/unfold behavior in dual panels

Sources: [CHANGE_LOG.md:83-100]()

#### v2.1.0 (February 2024)

- **Document recognition**: Added support for PDF, EPUB, and MOBI formats
- **UI improvements**: Option to hide tray icon and repeat last screenshot area
- **Text processing**: Updated text layout analysis engine

Sources: [CHANGE_LOG.md:101-111]()

### Version 2.0.x Series

#### v2.0.2 (January 2024)

- UI and settings refinements
- Text output format improvements
- Renderer compatibility improvements

Sources: [CHANGE_LOG.md:112-127]()

#### v2.0.1 (December 2023)

- **HTTP API**: Redesigned OCR interface with simplified parameter handling
- **Command-line**: Added `-->` and `-->>` for file output
- **Text encoding**: Optimized for better cross-application compatibility

Sources: [CHANGE_LOG.md:128-139]()

#### v2.0.0 (November 2023)

This major release represented a complete architecture redesign:

- **Plugin system**: Modular architecture for easier extension
- **QR code functionality**: Recognition and generation of QR codes and barcodes
- **Modern UI**: Theme switching (light/dark) and customizable tab system
- **Screenshot improvements**: Text overlay and better multi-monitor support
- **HTTP and CLI interfaces**: Enhanced programmatic access
- **Internationalization**: Multi-language UI support

Sources: [CHANGE_LOG.md:140-232]()

### Version 1.x Series

The 1.x series established the core functionality of Umi-OCR:

- **v1.3.7** (October 2023): Win7 x64 compatibility for Paddle engine
- **v1.3.6** (September 2023): Advanced paragraph merging options
- **v1.3.5** (June 2023): External tool integration via keypresses
- **v1.3.4** (April 2023): Screenshot preview and positioning improvements (1-year anniversary)
- **v1.3.3** (March 2023): Command-line interface and notification window
- **v1.3.2** (December 2022): Startup options and output format improvements
- **v1.3.1** (November 2022): Keyboard shortcut system rewrite and startup improvements
- **v1.3.0** (September 2022): Screen capture, system tray, and text post-processing
- **v1.0.0** (March 2022): Initial release, described as "Where the dream begins"

Sources: [CHANGE_LOG.md:233-334]()

## Feature Evolution

### Core OCR Capabilities

```mermaid
graph TD
    subgraph "OCR Engine Evolution"
        v10["v1.0.0 (2022-03)"]
        v13["v1.3.0 (2022-09)"]
        v135["v1.3.5 (2023-06)"]
        v20["v2.0.0 (2023-11)"]
        v213["v2.1.3 (2024-07)"]
        
        v10 --> |"Initial OCR"| v13
        v13 --> |"Text block post-processing"| v135
        v135 --> |"Engine process persistence"| v20
        v20 --> |"Plugin architecture"| v213
        v213 --> |"Cross-platform support"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:295-302](), [CHANGE_LOG.md:283-293](), [CHANGE_LOG.md:243-249](), [CHANGE_LOG.md:159-172](), [CHANGE_LOG.md:59-68]()

### User Interface Evolution

```mermaid
graph TD
    subgraph "UI Component Evolution"
        v10["v1.0.0"]
        v130["v1.3.0 (2022-09)"]
        v134["v1.3.4 (2023-04)"]
        v20["v2.0.0 (2023-11)"]
        v215["v2.1.5 (2025-03)"]
        
        v10 --> |"Basic UI"| v130
        v130 --> |"System tray + Screenshot"| v134
        v134 --> |"Screenshot preview"| v20
        v20 --> |"Theme switching + Customizable tabs"| v215
        v215 --> |"Flexible layouts + Logging"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:333-334](), [CHANGE_LOG.md:283-293](), [CHANGE_LOG.md:250-256](), [CHANGE_LOG.md:176-214](), [CHANGE_LOG.md:23-41]()

### Interface Expansion

```mermaid
graph LR
    subgraph "Interface Evolution"
        GUI["GUI Interface (v1.0)"]
        CLI["Command Line (v1.3.3)"]
        HTTP["HTTP API (v2.0)"]
        
        GUI --> |"Added in v1.3.3\n(2023-03)"| CLI
        GUI --> |"Enhanced in v2.0\n(2023-11)"| HTTP
        
        CLI --> |"Enhanced in v2.1.1\n(2024-03)"| CLIEnhanced["CLI with File Output"]
        HTTP --> |"Doc API in v2.1.3\n(2024-07)"| HTTPDoc["HTTP Document API"]
    end
```

Sources: [CHANGE_LOG.md:257-262](), [CHANGE_LOG.md:176-178](), [CHANGE_LOG.md:83-90](), [CHANGE_LOG.md:59-68]()

### Document Processing Support

```mermaid
graph TD
    subgraph "Document Support Evolution"
        v210["v2.1.0 (2024-02)"]
        v212["v2.1.2 (2024-06)"]
        v213["v2.1.3 (2024-07)"]
        
        v210 --> |"Added PDF/EPUB/MOBI support"| v212
        v212 --> |"Added single-layer PDF output"| v213
        v213 --> |"Added HTTP document API"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:101-111](), [CHANGE_LOG.md:69-82](), [CHANGE_LOG.md:59-68]()

### QR Code Functionality

```mermaid
graph TD
    subgraph "QR Code Feature Evolution"
        v20Dev["v2.0.0 dev (2023-10)"]
        v20["v2.0.0 (2023-11)"]
        v211["v2.1.1 (2024-03)"]
        v215["v2.1.5 (2025-03)"]
        
        v20Dev --> |"QR code recognition page"| v20
        v20 --> |"QR code generation"| v211
        v211 --> |"CLI and HTTP API for QR codes"| v215
        v215 --> |"Auto-refresh QR generation"| current["Current"]
    end
```

Sources: [CHANGE_LOG.md:176-191](), [CHANGE_LOG.md:148-160](), [CHANGE_LOG.md:83-90](), [CHANGE_LOG.md:23-41]()

## Platform Support Evolution

```mermaid
graph TD
    subgraph "Platform Support Timeline"
        win["Windows Support"]
        win7["Windows 7 Support"]
        linux["Linux Support"]
        docker["Docker Support"]
        
        v10["v1.0.0 (2022-03)"] --> |"Initial Windows support"| win
        v137["v1.3.7 (2023-10)"] --> |"Added Win7 x64 for Paddle"| win7
        v213["v2.1.3 (2024-07)"] --> |"Added Linux platform"| linux
        v213 --> |"Added container support"| docker
    end
```

Sources: [CHANGE_LOG.md:333-334](), [CHANGE_LOG.md:235-237](), [CHANGE_LOG.md:59-68]()

## Internationalization Evolution

The project has gradually expanded language support:

```mermaid
graph TD
    subgraph "Language Support Timeline"
        v20Dev["v2.0.0 dev (2023-09)"] --> |"Initial i18n support"| en["English"]
        v20Dev --> zh["Chinese (Simplified)"]
        v20 --> |"Human-reviewed"| zhTrad["Chinese (Traditional)"]
        v214["v2.1.4 (2024-08)"] --> |"Added"| pt["Portuguese"]
        v215["v2.1.5 (2025-03)"] --> |"Added"| ru["Russian"]
        v215 --> |"Added"| ta["Tamil"]
    end
```

Sources: [CHANGE_LOG.md:217-219](), [CHANGE_LOG.md:159-160](), [CHANGE_LOG.md:49-50](), [CHANGE_LOG.md:41](), [UmiOCR-data/about.json:29-147]()

## Version Numbering System

Umi-OCR uses semantic versioning with the following components:

| Component | Purpose | Example |
|-----------|---------|---------|
| major     | Significant architecture changes | 2 in 2.1.5 |
| minor     | Feature additions | 1 in 2.1.5 |
| patch     | Bug fixes and small improvements | 5 in 2.1.5 |
| prerelease | Development/beta versions | "dev" in 2.0.0-dev |
| prereleaseNumber | Sequence for prereleases | 0 in 2.0.0-dev.0 |

The version information is stored in `about.json` and processed by the `umi_about.py` module to generate the full version string.

Sources: [UmiOCR-data/about.json:1-10](), [UmiOCR-data/py_src/imports/umi_about.py:55-75]()

## Branch Organization

The project uses Git branches for version management:

- `main`: Current development branch, may contain unstable features
- `dev`: Development testing branch
- `release/x.y.z`: Stable release branches (e.g., `release/2.1.4`)

For studying or development purposes, it's recommended to use release branches rather than main or dev branches.

Sources: [CHANGE_LOG.md:1-17]()

## Running Different Versions

To run a specific version of Umi-OCR, you can:

1. Fork the desired branch to your own account and clone your repository
2. Use Git to clone a specific branch:
   ```
   git clone --single-branch --branch [branch-name] https://github.com/hiroi-sora/Umi-OCR.git
   ```
3. Download a ZIP package of the specific branch from the repository

Branch names follow the pattern `release/x.y.z` for stable releases.

Sources: [CHANGE_LOG.md:1-17]()

## Documentation and Interface Evolution

The program's documentation and interfaces have evolved alongside its functionality:

- Command-line interface documentation expanded in v2.1.5 with the addition of the `--reload` command
- HTTP API documentation has been significantly expanded with the addition of document processing APIs in v2.1.3
- The welcome screen and navigation system became more sophisticated in v2.0, with better organization of features

Sources: [docs/README_CLI.md:20-30](), [docs/http/api_doc.md:1-451](), [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml:1-135]()