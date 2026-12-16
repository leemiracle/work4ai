<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ui/options.ui](data/ui/options.ui)
- [src/urh/controller/MainController.py](src/urh/controller/MainController.py)
- [src/urh/controller/dialogs/OptionsDialog.py](src/urh/controller/dialogs/OptionsDialog.py)
- [src/urh/dev/PCAPNG.py](src/urh/dev/PCAPNG.py)
- [src/urh/main.py](src/urh/main.py)
- [src/urh/ui/ui_main.py](src/urh/ui/ui_main.py)
- [src/urh/util/util.py](src/urh/util/util.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This document provides a technical overview of the Universal Radio Hacker (URH) system architecture, explaining the main components and their interactions. It describes the core architectural patterns, controller hierarchy, and data flow within the system. For information about device interaction specifically, see [Device Abstraction Layer](#3).

## Core Architecture Overview

URH follows a Model-View-Controller (MVC) pattern with a modular and extensible design. The application is structured around a central `MainController` that manages multiple specialized tab controllers, each handling a specific aspect of radio protocol analysis.

```mermaid
graph TD
    subgraph "Core Application"
        MainController["MainController"]
        ProjectManager["ProjectManager"]
        PluginManager["PluginManager"]
        BackendHandler["BackendHandler"]
        
        MainController --> ProjectManager
        MainController --> PluginManager
    end
    
    subgraph "Tab Controllers"
        SignalTabController["SignalTabController"]
        CompareFrameController["CompareFrameController"]
        GeneratorTabController["GeneratorTabController"]
        SimulatorTabController["SimulatorTabController"]
        
        MainController --> SignalTabController
        MainController --> CompareFrameController
        MainController --> GeneratorTabController
        MainController --> SimulatorTabController
    end
    
    subgraph "Signal Processing"
        Signal["Signal"]
        ProtocolAnalyzer["ProtocolAnalyzer"]
        Modulation["Modulation"]
        
        SignalTabController --> Signal
        CompareFrameController --> ProtocolAnalyzer
        GeneratorTabController --> Modulation
    end
    
    subgraph "Device Interfaces"
        BackendHandler --> VirtualDevice["VirtualDevice"]
        VirtualDevice --> NativeDevice["Native Device"]
        VirtualDevice --> NetworkSDRInterface["NetworkSDRInterface"]
    end
```

Sources: [src/urh/controller/MainController.py:44-65](), [src/urh/main.py:182]()

## Application Launch Sequence

The application initialization starts in `main.py`, which serves as the entry point, setting up the environment, initializing required libraries, and creating the main controller.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant Qt as "QApplication"
    participant MC as "MainController"
    participant UI as "Ui_MainWindow"
    participant Setup as "Setup Functions"
    
    main->>Setup: fix_windows_stdout_stderr()
    main->>Setup: set_shared_library_path()
    main->>Setup: Import cython extensions
    main->>Qt: Create QApplication
    main->>Qt: Set window icon
    main->>Setup: set_icon_theme()
    main->>MC: Create MainController
    MC->>UI: setupUi()
    MC->>Setup: Create tab controllers
    MC->>Setup: Initialize undo stack
    MC->>Setup: Set up file models
    main->>Qt: app.exec_()
```

Sources: [src/urh/main.py:62-204]()

## Controller Hierarchy

The `MainController` is the central orchestrator of the application. It creates and manages specialized tab controllers for different aspects of signal processing and protocol analysis.

```mermaid
classDiagram
    class MainController {
        +ui: Ui_MainWindow
        +project_manager: ProjectManager
        +plugin_manager: PluginManager
        +signal_tab_controller: SignalTabController
        +compare_frame_controller: CompareFrameController
        +generator_tab_controller: GeneratorTabController
        +simulator_tab_controller: SimulatorTabController
        +undo_group: QUndoGroup
        +file_proxy_model: FileFilterProxyModel
        +create_connects()
        +add_signalfile()
        +add_protocol_file()
        +close_all_files()
        +save_project()
    }
    
    class SignalTabController {
        +signal_frames: List[SignalFrame]
        +signal_undo_stack: QUndoStack
        +add_signal_frame()
        +add_empty_frame()
        +close_all()
    }
    
    class CompareFrameController {
        +proto_analyzer: ProtocolAnalyzer
        +protocol_undo_stack: QUndoStack
        +add_protocol()
        +add_protocol_from_file()
        +refresh()
    }
    
    class GeneratorTabController {
        +table_model: GeneratorTableModel
        +generator_undo_stack: QUndoStack
        +refresh_tree()
        +refresh_table()
        +refresh_modulators()
    }
    
    class SimulatorTabController {
        +simulator_config: SimulatorConfiguration
        +simulator_scene: SimulatorScene
        +open_in_analysis_requested: pyqtSignal
        +rx_file_saved: pyqtSignal
    }
    
    MainController --> SignalTabController
    MainController --> CompareFrameController
    MainController --> GeneratorTabController
    MainController --> SimulatorTabController
```

Sources: [src/urh/controller/MainController.py:56-81](), [src/urh/controller/MainController.py:161-190]()

## Tab Functionality

URH is organized around four main tabs, each managed by a specialized controller:

1. **Interpretation Tab** - For signal visualization and initial demodulation
2. **Analysis Tab** - For protocol pattern analysis and message identification
3. **Generator Tab** - For creating and modifying signals to transmit
4. **Simulator Tab** - For modeling and testing communication protocols

```mermaid
graph TB
    subgraph "Main UI Tabs"
        Tab1["Interpretation Tab"]
        Tab2["Analysis Tab"]
        Tab3["Generator Tab"]
        Tab4["Simulator Tab"]
    end
    
    subgraph "Tab Controllers"
        STC["SignalTabController"]
        CFC["CompareFrameController"]
        GTC["GeneratorTabController"]
        StC["SimulatorTabController"]
    end
    
    Tab1 --- STC
    Tab2 --- CFC
    Tab3 --- GTC
    Tab4 --- StC
    
    subgraph "Primary Functions"
        STC --- F1["Signal Reception and Demodulation"]
        CFC --- F2["Message Analysis and Field Identification"]
        GTC --- F3["Signal Generation and Modulation"]
        StC --- F4["Protocol Simulation and Testing"]
    end
```

Sources: [src/urh/ui/ui_main.py:137-163](), [src/urh/controller/MainController.py:57-81]()

## Data Flow

Data flows through the system in a logical progression from signal capture to analysis to generation and simulation.

```mermaid
flowchart LR
    subgraph "Input Sources"
        SDR["SDR Hardware"]
        Files["Signal Files"]
        Network["Network Socket"]
    end
    
    subgraph "Signal Processing"
        Signal["Signal Class"]
        Demodulation["Demodulation"]
        ProtocolAnalyzer["Protocol Analysis"]
        FieldExtraction["Field Extraction"]
    end
    
    subgraph "Analysis & Editing"
        MessageType["Message Types"]
        ProtocolLabels["Protocol Labels"]
        Fuzzing["Fuzzing"]
    end
    
    subgraph "Output"
        GeneratedSignal["Generated Signal"]
        PCAPNG["PCAPNG Export"]
        Simulation["Simulation"]
    end
    
    SDR -- "Raw IQ Samples" --> Signal
    Files -- "Load" --> Signal
    Network -- "IQ Samples" --> Signal
    
    Signal -- "Raw Signal" --> Demodulation
    Demodulation -- "Bits" --> ProtocolAnalyzer
    ProtocolAnalyzer -- "Messages" --> FieldExtraction
    FieldExtraction -- "Labeled Fields" --> MessageType
    
    MessageType -- "Structure" --> ProtocolLabels
    ProtocolLabels -- "Variations" --> Fuzzing
    
    MessageType -- "Encode" --> GeneratedSignal
    ProtocolAnalyzer -- "Export" --> PCAPNG
    MessageType -- "Configure" --> Simulation
    
    GeneratedSignal -- "Transmit" --> SDR
    Simulation -- "Transmit" --> SDR
```

Sources: [src/urh/controller/MainController.py:416-461](), [src/urh/dev/PCAPNG.py:95-115]()

## Signal and Protocol Management

URH maintains a mapping between signal frames in the UI and protocol analyzers that process those signals. This allows for bidirectional communication where changes in the signal are reflected in protocol analysis and vice versa.

```mermaid
graph TB
    subgraph "UI Components"
        SignalFrame1["SignalFrame"]
        SignalFrame2["SignalFrame"]
        SignalFrame3["SignalFrame"]
    end
    
    subgraph "Data Processing"
        Proto1["ProtocolAnalyzer"]
        Proto2["ProtocolAnalyzer"]
        Proto3["ProtocolAnalyzer"]
    end
    
    subgraph "Mapping Dictionary"
        Dict["signal_protocol_dict"]
    end
    
    SignalFrame1 -- "key" --> Dict
    SignalFrame2 -- "key" --> Dict
    SignalFrame3 -- "key" --> Dict
    
    Dict -- "value" --> Proto1
    Dict -- "value" --> Proto2
    Dict -- "value" --> Proto3
    
    Proto1 -- "processes" --> Signal1["Signal"]
    Proto2 -- "processes" --> Signal2["Signal"]
    Proto3 -- "processes" --> Signal3["Signal"]
```

Sources: [src/urh/controller/MainController.py:114](), [src/urh/controller/MainController.py:445](), [src/urh/controller/MainController.py:473-482]()

## Project Management and Persistence

The `ProjectManager` handles saving and loading projects, managing participants, and maintaining device configurations.

```mermaid
classDiagram
    class ProjectManager {
        +project_path: str
        +project_file: str
        +participants: list
        +device_conf: dict
        +description: str
        +get_all_messages()
        +set_project_folder()
        +read_project_file_for_signal()
        +save_project()
        +project_loaded_status_changed: pyqtSignal
    }
    
    class MainController {
        +project_manager: ProjectManager
    }
    
    class SignalTabController {
        +project_manager: ProjectManager
    }
    
    class CompareFrameController {
        +project_manager: ProjectManager
    }
    
    class GeneratorTabController {
        +project_manager: ProjectManager
    }
    
    class SimulatorTabController {
        +project_manager: ProjectManager
    }
    
    MainController --> ProjectManager
    ProjectManager <-- SignalTabController
    ProjectManager <-- CompareFrameController
    ProjectManager <-- GeneratorTabController
    ProjectManager <-- SimulatorTabController
```

Sources: [src/urh/controller/MainController.py:55](), [src/urh/controller/MainController.py:334-334](), [src/urh/controller/MainController.py:637-643]()

## Plugin System

URH includes a plugin system for extending functionality. Plugins are managed by the `PluginManager` class which handles plugin discovery, loading, and integration.

```mermaid
graph TD
    PluginManager["PluginManager"] --> Plugin1["Plugin 1"]
    PluginManager --> Plugin2["Plugin 2"]
    PluginManager --> PluginN["Plugin N"]
    
    MainController["MainController"] --> PluginManager
    
    subgraph "Plugin Integration Points"
        CompareFrameController["CompareFrameController"] -- "Uses" --> PluginManager
        OptionsDialog["OptionsDialog"] -- "Configures" --> PluginManager
    end
```

Sources: [src/urh/controller/MainController.py:56](), [src/urh/controller/MainController.py:62-64]()

## Configuration and Settings

URH uses a settings system for storing user preferences and application configuration. These settings are managed through the `OptionsDialog` and are persisted across application sessions.

```mermaid
graph TB
    subgraph "Settings Management"
        Settings["settings module"]
        OptionsDialog["OptionsDialog"]
        
        OptionsDialog -- "reads/writes" --> Settings
        MainController -- "reads" --> Settings
    end
    
    subgraph "Configuration Categories"
        ViewSettings["View Settings"]
        DeviceSettings["Device Settings"]
        FieldTypeSettings["Field Type Settings"]
        GenerationSettings["Generation Settings"]
        PluginSettings["Plugin Settings"]
    end
    
    OptionsDialog --> ViewSettings
    OptionsDialog --> DeviceSettings
    OptionsDialog --> FieldTypeSettings
    OptionsDialog --> GenerationSettings
    OptionsDialog --> PluginSettings
    
    MainController -- "applies" --> ViewSettings
```

Sources: [src/urh/controller/dialogs/OptionsDialog.py:172-283](), [src/urh/controller/dialogs/OptionsDialog.py:683-699]()

## Extension Management

URH supports native device extensions that can be built for improved performance. These extensions are managed through the options dialog.

```mermaid
graph TB
    subgraph "Extension Management"
        OptionsDialog["OptionsDialog"]
        ExtensionHelper["ExtensionHelper"]
        DeviceExtensions["Device Extensions"]
        
        OptionsDialog -- "rebuild_native()" --> ExtensionHelper
        ExtensionHelper -- "builds" --> DeviceExtensions
    end
    
    subgraph "Extension Types"
        HackRF["HackRF Extension"]
        RTLSDR["RTL-SDR Extension"]
        LimeSDR["LimeSDR Extension"]
        Airspy["Airspy Extension"]
        PlutoSDR["PlutoSDR Extension"]
        USRP["USRP Extension"]
    end
    
    DeviceExtensions --> HackRF
    DeviceExtensions --> RTLSDR
    DeviceExtensions --> LimeSDR
    DeviceExtensions --> Airspy
    DeviceExtensions --> PlutoSDR
    DeviceExtensions --> USRP
```

Sources: [src/urh/controller/dialogs/OptionsDialog.py:545-623](), [tests/test_util.py:151-186]()

## UI Structure and Component Relationships

The UI design follows a tab-based approach with nested widgets for specialized functionality.

```mermaid
graph TD
    subgraph "Main Window"
        CentralWidget["Central Widget"]
        MenuBar["Menu Bar"]
        Splitter["Splitter"]
    end
    
    subgraph "Left Panel"
        FileTree["File Tree"]
        ProjectTabs["Project Tabs"]
    end
    
    subgraph "Main Tabs"
        InterpretationTab["Interpretation Tab"]
        AnalysisTab["Analysis Tab"]
        GeneratorTab["Generator Tab"]
        SimulatorTab["Simulator Tab"]
    end
    
    CentralWidget --> Splitter
    Splitter --> LeftPanel["Left Panel"]
    Splitter --> MainTabs["Tab Widget"]
    
    LeftPanel --> FileTree
    LeftPanel --> ProjectTabs
    
    MainTabs --> InterpretationTab
    MainTabs --> AnalysisTab
    MainTabs --> GeneratorTab
    MainTabs --> SimulatorTab
```

Sources: [src/urh/ui/ui_main.py:23-42](), [src/urh/ui/ui_main.py:95-163]()

## Error Handling and Logging

URH implements a comprehensive error handling and logging system to track issues and provide feedback to users.

```mermaid
graph LR
    subgraph "Error Handling"
        Errors["Errors Class"]
        Logger["Logger"]
        
        MainController -- "catches exceptions" --> Errors
        Errors -- "logs" --> Logger
    end
    
    subgraph "Error Types"
        Exception1["No Device Error"]
        Exception2["File Loading Error"]
        Exception3["Native Extension Error"]
    end
    
    Errors --> Exception1
    Errors --> Exception2
    Errors --> Exception3
```

Sources: [src/urh/controller/MainController.py:502-504](), [src/urh/util/Logger.py]()

## System Utilities

URH provides various utility functions for common operations like file handling, UI styling, and system integration.

```mermaid
classDiagram
    class util {
        +set_icon_theme()
        +get_free_port()
        +set_shared_library_path()
        +get_shared_library_path()
        +convert_bits_to_string()
        +hex2bit()
        +ascii2bit()
        +create_textbox_dialog()
        +set_splitter_stylesheet()
    }
    
    class FileOperator {
        +RECENT_PATH: str
        +archives: dict
        +uncompress_archives()
    }
    
    MainController --> util
    MainController --> FileOperator
```

Sources: [src/urh/util/util.py:42-50](), [src/urh/util/util.py:507-523](), [src/urh/controller/MainController.py:50]()

## Summary

The URH system architecture follows a modular, MVC-based design that separates concerns between data handling, processing, and user interface components. The main controller serves as the central coordinator, managing specialized controllers for different aspects of signal analysis and protocol manipulation. The plugin system and device abstraction layer provide extensibility, allowing the application to adapt to various devices and use cases.

---

