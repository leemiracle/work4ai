<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [App/Loader.cpp](App/Loader.cpp)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This document provides a comprehensive overview of SigDigger's software architecture, covering the core design patterns, component relationships, and system organization. It focuses on how the major subsystems interact and the key architectural decisions that enable SigDigger's extensible signal analysis capabilities.

For information about building and installation procedures, see [Building and Installation](#2.1). For details about specific UI components and their usage, see [Core Components](#4).

## Overall System Architecture

SigDigger follows a layered architecture with clear separation between the application layer, UI mediation layer, and the underlying Suscan signal processing library. The system uses several key design patterns including the Mediator pattern for UI coordination, Factory pattern for extensible components, and Singleton pattern for global state management.

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        Application["Application"]
        AppUI["AppUI"]
        AppConfig["AppConfig"]
    end
    
    subgraph "UI Mediation Layer"
        UIMediator["UIMediator"]
        RequestTracker["AnalyzerRequestTracker"]
        RemoteControl["RemoteControlServer"]
    end
    
    subgraph "UI Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"] 
        PanoramicDialog["PanoramicDialog"]
        TabWidgets["TabWidget instances"]
        ToolWidgets["ToolWidget instances"]
        InspectionWidgets["InspectionWidget instances"]
    end
    
    subgraph "Plugin System"
        Singleton["Suscan::Singleton"]
        Factories["Factory Classes"]
        PluginCallbacks["Plugin Callbacks"]
    end
    
    subgraph "Core Libraries"
        SuscanAnalyzer["Suscan::Analyzer"]
        SuscanSource["Suscan::Source"]
        SigUtils["SigUtils Library"]
        Qt["Qt Framework"]
    end
    
    Application --> AppUI
    Application --> UIMediator
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> TabWidgets
    UIMediator --> RequestTracker
    UIMediator --> RemoteControl
    
    Singleton --> Factories
    Factories --> TabWidgets
    Factories --> ToolWidgets
    Factories --> InspectionWidgets
    
    UIMediator --> SuscanAnalyzer
    SuscanAnalyzer --> SuscanSource
    SuscanAnalyzer --> SigUtils
    
    Application --> Singleton
    UIMediator --> AppConfig
```

Sources: [App/Application.cpp:63-69](), [UIMediator/UIMediator.cpp:735-797](), [Suscan/Library.cpp:95-122]()

## Application Structure and Lifecycle

The `Application` class serves as the main entry point and orchestrates the overall application lifecycle. It manages the creation and coordination of the core subsystems, handles signal capture operations, and provides the primary event loop integration.

**Application Lifecycle Flow**

```mermaid
flowchart TD
    Start["Application Constructor"] --> InitSingleton["Initialize Suscan::Singleton"]
    InitSingleton --> CreateMediator["Create UIMediator"]
    CreateMediator --> SetupDeviceObserver["Setup DeviceObservable Thread"]
    
    SetupDeviceObserver --> RunMethod["Application::run()"]
    RunMethod --> LoadConfig["Load Serialized Config"]
    LoadConfig --> PostLoadInit["AppUI::postLoadInit()"]
    PostLoadInit --> ConnectSignals["Connect UI Signals"]
    ConnectSignals --> StartTimers["Start UI Timer & Config Timer"]
    StartTimers --> ShowWindow["Show Main Window"]
    
    ShowWindow --> EventLoop["Qt Event Loop"]
    
    EventLoop --> CaptureStart["Capture Start Request"]
    CaptureStart --> CreateAnalyzer["Create Suscan::Analyzer"]
    CreateAnalyzer --> ConnectAnalyzer["Connect Analyzer Signals"]
    ConnectAnalyzer --> SetRunningState["Set RUNNING State"]
    
    EventLoop --> CaptureStop["Capture Stop Request"]
    CaptureStop --> HaltAnalyzer["Halt Analyzer"]
    HaltAnalyzer --> SetHaltedState["Set HALTED State"]
    
    EventLoop --> AppExit["Application Exit"]
    AppExit --> SaveConfig["Save Configuration"]
    SaveConfig --> Cleanup["Cleanup Resources"]
```

The `Application` class maintains several key state variables and manages transitions between different operational modes:

- **HALTED**: No signal processing active
- **RUNNING**: Active signal analysis with `Suscan::Analyzer`
- **HALTING**: Graceful shutdown in progress
- **RESTARTING**: Preparing to restart with new configuration

Sources: [App/Application.cpp:63-123](), [include/Application.h:52-101]()

## UI Mediation System

The `UIMediator` class implements the Mediator pattern to centralize communication between UI components and manage application state. This design decouples individual UI widgets from each other and provides a single point of control for complex interactions.

**UIMediator Component Coordination**

```mermaid
graph TB
    subgraph "UIMediator Core"
        UIMediator["UIMediator"]
        ComponentRegistry["m_components QList"]
        TabRegistry["m_tabWidgets QList"]
        InspectorRegistry["m_inspectors QList"]
        State["m_state (HALTED/RUNNING/etc)"]
    end
    
    subgraph "UI Component Management"
        RegisterComponent["registerUIComponent()"]
        ConfigureComponent["configureUIComponent()"]
        UnregisterComponent["unregisterUIComponent()"]
        AddTabWidget["addTabWidget()"]
        FloatTabWidget["floatTabWidget()"]
    end
    
    subgraph "State Propagation"
        SetState["setState()"]
        RefreshUI["refreshUI()"]
        PropagateState["Propagate to Components"]
        NotifySourceInfo["notifySourceInfo()"]
        NotifyTimeStamp["notifyTimeStamp()"]
    end
    
    subgraph "Message Routing"
        FeedPSD["feedPSD()"]
        FeedPanSpectrum["feedPanSpectrum()"]
        AnalyzerMessages["Analyzer Messages"]
        InspectorMessages["Inspector Messages"]
    end
    
    UIMediator --> ComponentRegistry
    UIMediator --> TabRegistry
    UIMediator --> InspectorRegistry
    UIMediator --> State
    
    RegisterComponent --> ComponentRegistry
    ConfigureComponent --> ComponentRegistry
    AddTabWidget --> TabRegistry
    
    SetState --> State
    SetState --> PropagateState
    RefreshUI --> PropagateState
    
    FeedPSD --> AnalyzerMessages
    FeedPanSpectrum --> AnalyzerMessages
```

The `UIMediator` manages component lifecycle through a registration system where each UI component calls `registerUIComponent()` during initialization and `unregisterUIComponent()` during cleanup. This allows centralized configuration management and state synchronization.

Sources: [UIMediator/UIMediator.cpp:159-191](), [UIMediator/UIMediator.cpp:824-867](), [include/UIMediator.h:129-149]()

## Plugin and Factory Architecture

SigDigger uses an extensible plugin architecture based on factory patterns to allow dynamic creation of UI components. The `Suscan::Singleton` class manages factory registration and provides a plugin callback system for delayed initialization.

**Factory Registration and Component Creation**

```mermaid
graph TD
    subgraph "Factory Registration"
        DefaultRegistration["Default/Registration.cpp"]
        PluginRegistration["Plugin Registration"]
        SingletonRegistry["Suscan::Singleton Factory Lists"]
    end
    
    subgraph "Factory Types"
        ToolWidgetFactory["ToolWidgetFactory"]
        TabWidgetFactory["TabWidgetFactory"]
        InspectionWidgetFactory["InspectionWidgetFactory"]
        SourceConfigWidgetFactory["SourceConfigWidgetFactory"]
        ToolBarWidgetFactory["ToolBarWidgetFactory"]
        UIListenerFactory["UIListenerFactory"]
    end
    
    subgraph "Component Creation"
        InitSidePanel["UIMediator::initSidePanel()"]
        InitToolBarWidgets["UIMediator::initToolBarWidgets()"]
        InitUIListeners["UIMediator::initUIListeners()"]
        OpenInspectorTab["UIMediator::openInspectorTab()"]
    end
    
    subgraph "Concrete Factories"
        AudioWidgetFactory["AudioWidgetFactory"]
        SourceWidgetFactory["SourceWidgetFactory"]
        GenericInspectorFactory["GenericInspectorFactory"]
        RMSInspectorFactory["RMSInspectorFactory"]
        FileSourcePageFactory["FileSourcePageFactory"]
    end
    
    DefaultRegistration --> SingletonRegistry
    PluginRegistration --> SingletonRegistry
    
    SingletonRegistry --> ToolWidgetFactory
    SingletonRegistry --> TabWidgetFactory
    SingletonRegistry --> InspectionWidgetFactory
    SingletonRegistry --> SourceConfigWidgetFactory
    
    AudioWidgetFactory --> ToolWidgetFactory
    SourceWidgetFactory --> ToolWidgetFactory
    GenericInspectorFactory --> InspectionWidgetFactory
    RMSInspectorFactory --> InspectionWidgetFactory
    FileSourcePageFactory --> SourceConfigWidgetFactory
    
    InitSidePanel --> ToolWidgetFactory
    InitToolBarWidgets --> ToolBarWidgetFactory
    InitUIListeners --> UIListenerFactory
    OpenInspectorTab --> InspectionWidgetFactory
```

The factory system enables runtime component creation without requiring compile-time knowledge of all available widgets. Each factory implements a `make()` method that returns a configured instance of its widget type.

Sources: [UIMediator/UIMediator.cpp:689-733](), [Suscan/Library.cpp:1097-1180](), [SigDigger.pro:107-142]()

## Signal Processing Pipeline

The signal processing pipeline centers around the `Suscan::Analyzer` class, which manages signal acquisition, processing, and message dispatch. Data flows from signal sources through various processing stages to UI components via the message system.

**Signal Processing Data Flow**

```mermaid
flowchart TD
    subgraph "Signal Sources"
        Hardware["SDR Hardware"]
        FileSource["Signal Files"]
        NetworkSource["Network Sources"]
        RemoteAnalyzer["Remote Analyzer"]
    end
    
    subgraph "Suscan Core"
        SourceConfig["Suscan::Source::Config"]
        SuscanSource["Suscan::Source"]
        SuscanAnalyzer["Suscan::Analyzer"]
        AnalyzerParams["AnalyzerParams"]
    end
    
    subgraph "Message Types"
        PSDMessage["PSDMessage"]
        SamplesMessage["SamplesMessage"]
        InspectorMessage["InspectorMessage"]
        StatusMessage["StatusMessage"]
        SourceInfoMessage["SourceInfoMessage"]
    end
    
    subgraph "UI Processing"
        FeedPSD["UIMediator::feedPSD()"]
        SpectrumAverager["Averager"]
        MainSpectrum["MainSpectrum Display"]
        TimeWindow["TimeWindow"]
        InspectionWidgets["InspectionWidget instances"]
    end
    
    subgraph "Configuration Flow"
        ProfileConfig["Profile Configuration"]
        HotApply["Application::hotApplyProfile()"]
        SetFrequency["Analyzer::setFrequency()"]
        SetBandwidth["Analyzer::setBandwidth()"]
    end
    
    Hardware --> SourceConfig
    FileSource --> SourceConfig
    NetworkSource --> SourceConfig
    RemoteAnalyzer --> SourceConfig
    
    SourceConfig --> SuscanSource
    SuscanSource --> SuscanAnalyzer
    AnalyzerParams --> SuscanAnalyzer
    
    SuscanAnalyzer --> PSDMessage
    SuscanAnalyzer --> SamplesMessage
    SuscanAnalyzer --> InspectorMessage
    SuscanAnalyzer --> StatusMessage
    SuscanAnalyzer --> SourceInfoMessage
    
    PSDMessage --> FeedPSD
    FeedPSD --> SpectrumAverager
    SpectrumAverager --> MainSpectrum
    
    SamplesMessage --> TimeWindow
    InspectorMessage --> InspectionWidgets
    
    ProfileConfig --> HotApply
    HotApply --> SetFrequency
    HotApply --> SetBandwidth
```

The pipeline supports both real-time and replay modes, with different message flow patterns depending on the source type. The `AnalyzerRequestTracker` manages asynchronous requests to the analyzer and coordinates responses with UI components.

Sources: [App/Application.cpp:358-457](), [App/Application.cpp:687-711](), [UIMediator/UIMediator.cpp:512-529]()

## Configuration Management

SigDigger implements a hierarchical configuration system with persistent storage managed by the `Suscan::Singleton` and `AppConfig` classes. Configuration data flows between UI components, application state, and persistent storage through well-defined interfaces.

**Configuration Architecture**

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppConfig["AppConfig"]
        SourceConfig["Source::Config"]
        AnalyzerParams["AnalyzerParams"]
        ColorConfig["ColorConfig"]
        GuiConfig["GuiConfig"]
        AudioConfig["AudioConfig"]
        RemoteControlConfig["RemoteControlConfig"]
    end
    
    subgraph "Persistence Layer"
        SuscanSingleton["Suscan::Singleton"]
        ConfigContext["ConfigContext"]
        ObjectSerialization["Suscan::Object"]
        FileStorage["Configuration Files"]
    end
    
    subgraph "UI Configuration"
        ConfigDialog["ConfigDialog"]
        ProfileConfigTab["ProfileConfigTab"]
        ColorConfigTab["ColorConfigTab"]
        AudioConfigTab["AudioConfigTab"]
        LocationConfigTab["LocationConfigTab"]
    end
    
    subgraph "Component Config"
        UIComponentConfig["UIComponent::getSerializedConfig()"]
        ComponentFactoryName["Component::factoryName()"]
        PersistentWidget["PersistentWidget"]
    end
    
    AppConfig --> SourceConfig
    AppConfig --> AnalyzerParams
    AppConfig --> ColorConfig
    AppConfig --> GuiConfig
    AppConfig --> AudioConfig
    
    SuscanSingleton --> ConfigContext
    ConfigContext --> ObjectSerialization
    ObjectSerialization --> FileStorage
    
    ConfigDialog --> ProfileConfigTab
    ConfigDialog --> ColorConfigTab
    ConfigDialog --> AudioConfigTab
    ConfigDialog --> LocationConfigTab
    
    ProfileConfigTab --> SourceConfig
    ColorConfigTab --> ColorConfig
    AudioConfigTab --> AudioConfig
    
    UIComponentConfig --> ComponentFactoryName
    ComponentFactoryName --> SuscanSingleton
    PersistentWidget --> ObjectSerialization
```

The configuration system supports both application-wide settings and per-component configuration. Components that inherit from `PersistentWidget` automatically participate in the configuration persistence system through their `serialize()` and `deserialize()` methods.

Sources: [UIMediator/UIMediator.cpp:159-169](), [UIMediator/UIMediator.cpp:1111-1129](), [UIMediator/UIMediator.cpp:1161-1246](), [Suscan/Library.cpp:680-687]()

---

