<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [App/Loader.cpp](App/Loader.cpp)
- [Audio/AudioFileSaver.cpp](Audio/AudioFileSaver.cpp)
- [Default/Inspection/InspToolWidgetFactory.cpp](Default/Inspection/InspToolWidgetFactory.cpp)
- [Default/Inspection/InspToolWidgetFactory.h](Default/Inspection/InspToolWidgetFactory.h)
- [SigDigger.pro](SigDigger.pro)
- [Suscan/Library.cpp](Suscan/Library.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [i18n/SigDigger_en_US.ts](i18n/SigDigger_en_US.ts)
- [i18n/SigDigger_zh_CN.ts](i18n/SigDigger_zh_CN.ts)
- [include/Application.h](include/Application.h)
- [include/Suscan/Library.h](include/Suscan/Library.h)
- [include/UIMediator.h](include/UIMediator.h)
- [main.cpp](main.cpp)

</details>



## Purpose and Scope

This document provides a comprehensive overview of SigDigger, a Qt-based software-defined radio (SDR) signal analysis application. SigDigger enables users to analyze RF signals in both frequency and time domains, supporting various signal sources including SDR hardware, recorded signal files, and remote analyzers. The application is built on top of the Suscan signal processing library and features an extensible plugin architecture.

This overview covers the core application architecture, plugin system, signal processing pipeline, and UI organization. For detailed information about specific subsystems, see [Application Structure and Lifecycle](#3.1), [UI System and Mediation](#3.2), [Signal Processing Pipeline](#3.3), and [Plugin and Factory System](#3.4).

## High-Level Application Architecture

SigDigger follows a layered architecture with clear separation between the application core, UI mediation layer, signal processing backend, and plugin system.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application"]
        AppUI["AppUI"]
        MainWindow["MainWindow"]
    end
    
    subgraph "UI Mediation Layer" 
        UIMediator["UIMediator"]
        AppConfig["AppConfig"]
    end
    
    subgraph "UI Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"] 
        PanoramicDialog["PanoramicDialog"]
        ToolWidgets["Tool Widgets"]
        TabWidgets["Tab Widgets"]
        InspWidgets["Inspection Widgets"]
    end
    
    subgraph "Signal Processing Backend"
        SuscanAnalyzer["Suscan::Analyzer"]
        SuscanSource["Suscan::Source"]
        SuscanLib["Suscan Library"]
    end
    
    subgraph "Plugin System"
        Singleton["Suscan::Singleton"]
        Factories["Widget Factories"]
        Registration["Registration System"]
    end
    
    subgraph "External Systems"
        Hardware["SDR Hardware"]
        Files["Signal Files"] 
        Network["Remote Analyzers"]
    end
    
    App --> UIMediator
    App --> AppUI
    UIMediator --> AppConfig
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> ToolWidgets
    UIMediator --> TabWidgets
    UIMediator --> InspWidgets
    
    UIMediator --> SuscanAnalyzer
    SuscanAnalyzer --> SuscanSource
    SuscanSource --> Hardware
    SuscanSource --> Files
    SuscanSource --> Network
    
    Singleton --> Factories
    Factories --> ToolWidgets
    Factories --> TabWidgets
    Factories --> InspWidgets
    Registration --> Singleton
```

Sources: [App/Application.cpp:63-75](), [UIMediator/UIMediator.cpp:735-797](), [Suscan/Library.cpp:95-122]()

## Core Application Components

The application's main entry point and lifecycle management are handled by several key classes that work together to initialize, configure, and run the signal analysis system.

```mermaid
graph TB
    main["main()"] --> Loader["Loader"]
    Loader --> Application["Application"]
    Loader --> InitThread["InitThread"]
    
    Application --> UIMediator["UIMediator"]
    Application --> AppUI["AppUI"]
    Application --> SuscanAnalyzer["std::unique_ptr<Suscan::Analyzer>"]
    Application --> Scanner["Scanner*"]
    
    UIMediator --> AppConfig["AppConfig*"]
    UIMediator --> MainWindow["QMainWindow*"]
    UIMediator --> RequestTracker["Suscan::AnalyzerRequestTracker*"]
    UIMediator --> Components["QList<UIComponent*>"]
    UIMediator --> TabWidgets["QList<TabWidget*>"]
    UIMediator --> Inspectors["QList<InspectionWidget*>"]
    
    InitThread --> SuscanSingleton["Suscan::Singleton"]
    SuscanSingleton --> DeviceFacade["Suscan::DeviceFacade"]
```

Sources: [main.cpp:183-251](), [App/Application.cpp:52-75](), [UIMediator/UIMediator.cpp:51-154](), [App/Loader.cpp:94-145]()

The `Application` class serves as the primary controller, managing the analyzer lifecycle and coordinating between the UI and signal processing subsystems. The `UIMediator` acts as the central coordinator for all UI components, implementing the mediator pattern to manage complex interactions between different parts of the interface.

## Plugin and Factory Architecture

SigDigger uses an extensible plugin architecture that allows dynamic registration of UI components through factory patterns. This system enables modularity and extensibility without modifying core application code.

```mermaid
graph TB
    subgraph "Registration System"
        Registration["Default/Registration.cpp"] --> SuscanSingleton["Suscan::Singleton"]
    end
    
    subgraph "Factory Base Classes"
        ToolWidgetFactory["ToolWidgetFactory"]
        TabWidgetFactory["TabWidgetFactory"]
        InspectionWidgetFactory["InspectionWidgetFactory"] 
        SourceConfigWidgetFactory["SourceConfigWidgetFactory"]
        ToolBarWidgetFactory["ToolBarWidgetFactory"]
        UIListenerFactory["UIListenerFactory"]
    end
    
    subgraph "Concrete Factories"
        AudioWidgetFactory["AudioWidgetFactory"] --> ToolWidgetFactory
        SourceWidgetFactory["SourceWidgetFactory"] --> ToolWidgetFactory
        InspToolWidgetFactory["InspToolWidgetFactory"] --> ToolWidgetFactory
        FFTWidgetFactory["FFTWidgetFactory"] --> ToolWidgetFactory
        
        GenericInspectorFactory["GenericInspectorFactory"] --> InspectionWidgetFactory
        RMSInspectorFactory["RMSInspectorFactory"] --> InspectionWidgetFactory
        
        FileSourcePageFactory["FileSourcePageFactory"] --> SourceConfigWidgetFactory
        SoapySDRSourcePageFactory["SoapySDRSourcePageFactory"] --> SourceConfigWidgetFactory
    end
    
    subgraph "Widget Instances"
        AudioWidget["AudioWidget"]
        SourceWidget["SourceWidget"]
        InspToolWidget["InspToolWidget"] 
        GenericInspector["GenericInspector"]
        RMSInspector["RMSInspector"]
    end
    
    Registration --> ToolWidgetFactory
    Registration --> TabWidgetFactory
    Registration --> InspectionWidgetFactory
    Registration --> SourceConfigWidgetFactory
    
    SuscanSingleton --> UIMediator["UIMediator"]
    UIMediator --> AudioWidget
    UIMediator --> SourceWidget
    UIMediator --> InspToolWidget
    UIMediator --> GenericInspector
    UIMediator --> RMSInspector
```

Sources: [UIMediator/UIMediator.cpp:689-732](), [include/Suscan/Library.h:277-290](), [Default/Inspection/InspToolWidgetFactory.cpp:25-50](), [Suscan/Library.cpp:449-486]()

The factory system is initialized during startup through the `Registration` system, which registers concrete factory implementations with the `Suscan::Singleton`. The `UIMediator` then uses these factories to dynamically create UI components as needed.

## Signal Processing Data Flow

The signal processing pipeline follows a message-driven architecture where data flows from signal sources through the Suscan analyzer to UI components via the UIMediator.

```mermaid
graph TB
    subgraph "Signal Sources"
        Hardware["SDR Hardware"]
        FileSource["Signal Files"] 
        RemoteAnalyzer["Remote Analyzers"]
        NetworkSources["Network Sources"]
    end
    
    subgraph "Suscan Core"
        SourceConfig["Suscan::Source::Config"] 
        Analyzer["Suscan::Analyzer"]
        Messages["Message Types"]
    end
    
    subgraph "Message Types"
        PSDMessage["PSDMessage"]
        SamplesMessage["SamplesMessage"]
        InspectorMessage["InspectorMessage"] 
        SourceInfoMessage["SourceInfoMessage"]
        StatusMessage["StatusMessage"]
    end
    
    subgraph "Application Layer"
        Application["Application"]
        UIMediator["UIMediator"]
    end
    
    subgraph "UI Display Components"
        MainSpectrum["MainSpectrum"]
        TimeWindow["TimeWindow"]
        Inspectors["Inspection Widgets"]
        AudioWidget["AudioWidget"]
    end
    
    Hardware --> SourceConfig
    FileSource --> SourceConfig
    RemoteAnalyzer --> SourceConfig
    NetworkSources --> SourceConfig
    
    SourceConfig --> Analyzer
    Analyzer --> PSDMessage
    Analyzer --> SamplesMessage
    Analyzer --> InspectorMessage
    Analyzer --> SourceInfoMessage
    Analyzer --> StatusMessage
    
    PSDMessage --> Application
    SamplesMessage --> Application
    InspectorMessage --> Application
    SourceInfoMessage --> Application
    StatusMessage --> Application
    
    Application --> UIMediator
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> Inspectors
    UIMediator --> AudioWidget
```

Sources: [App/Application.cpp:269-312](), [App/Application.cpp:512-544](), [UIMediator/UIMediator.cpp:824-865](), [include/UIMediator.h:129-141]()

Messages flow from the `Suscan::Analyzer` to the `Application` class through Qt's signal-slot mechanism, then get routed to appropriate UI components via the `UIMediator`. This architecture ensures loose coupling between signal processing and UI layers.

## UI Component Organization

The UI system is organized around the mediator pattern, with `UIMediator` coordinating interactions between various specialized display and control components.

```mermaid
graph TB
    subgraph "Main Window Structure"
        MainWindow["MainWindow"] --> MainTab["QTabWidget (mainTab)"]
        MainWindow --> MenuBar["Menu Bar"]
        MainWindow --> ToolBars["Tool Bars"]
        MainWindow --> StatusBar["Status Bar"]
    end
    
    subgraph "Primary Display Components"
        MainSpectrum["MainSpectrum"] 
        TimeWindow["TimeWindow"]
        PanoramicDialog["PanoramicDialog"]
    end
    
    subgraph "Side Panel Components"
        ToolWidgets["Tool Widgets"]
        SourceWidget["SourceWidget"]
        AudioWidget["AudioWidget"]
        InspToolWidget["InspToolWidget"]
        FFTWidget["FFTWidget"]
    end
    
    subgraph "Tab System"
        TabWidgets["Tab Widgets"]
        FloatingTabWindow["FloatingTabWindow"]
        DefaultTabWidget["DefaultTabWidget"]
    end
    
    subgraph "Configuration Dialogs"
        ConfigDialog["ConfigDialog"]
        DeviceDialog["DeviceDialog"] 
        BookmarkManagerDialog["BookmarkManagerDialog"]
        LogDialog["LogDialog"]
    end
    
    MainTab --> MainSpectrum
    MainTab --> TabWidgets
    
    MainSpectrum --> ToolWidgets
    ToolWidgets --> SourceWidget
    ToolWidgets --> AudioWidget
    ToolWidgets --> InspToolWidget
    ToolWidgets --> FFTWidget
    
    TabWidgets --> FloatingTabWindow
    TabWidgets --> DefaultTabWidget
    
    UIMediator["UIMediator"] --> MainWindow
    UIMediator --> MainSpectrum
    UIMediator --> TimeWindow
    UIMediator --> PanoramicDialog
    UIMediator --> ConfigDialog
    UIMediator --> DeviceDialog
```

Sources: [UIMediator/UIMediator.cpp:194-234](), [UIMediator/UIMediator.cpp:687-703](), [Components/MainWindow.cpp](), [UIMediator/UIMediator.cpp:294-376]()

The main interface centers around the `MainSpectrum` display for frequency domain analysis, with supporting tool widgets in side panels and additional analysis capabilities available through tabs that can be docked or floated as separate windows.

## Configuration and State Management

Configuration and application state are managed through a hierarchical system with persistence capabilities and runtime synchronization across components.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        AppConfig["AppConfig"]
        SourceConfig["Suscan::Source::Config"]
        AnalyzerParams["Suscan::AnalyzerParams"] 
        ColorConfig["ColorConfig"]
        GuiConfig["GuiConfig"]
        AudioConfig["AudioConfig"]
    end
    
    subgraph "Persistence Layer"
        Singleton["Suscan::Singleton"]
        ConfigContext["ConfigContext"]
        SuscanObject["Suscan::Object"]
    end
    
    subgraph "Runtime State"
        UIState["UI Component States"]
        AnalyzerState["Analyzer State"]
        ProfileState["Profile State"]
    end
    
    subgraph "Configuration UI"
        ConfigDialog["ConfigDialog"]
        ProfileConfigTab["ProfileConfigTab"]
        ColorConfigTab["ColorConfigTab"] 
        AudioConfigTab["AudioConfigTab"]
        LocationConfigTab["LocationConfigTab"]
    end
    
    AppConfig --> SourceConfig
    AppConfig --> AnalyzerParams
    AppConfig --> ColorConfig
    AppConfig --> GuiConfig
    AppConfig --> AudioConfig
    
    Singleton --> ConfigContext
    ConfigContext --> SuscanObject
    
    UIMediator["UIMediator"] --> AppConfig
    UIMediator --> UIState
    UIMediator --> AnalyzerState
    UIMediator --> ProfileState
    
    ConfigDialog --> ProfileConfigTab
    ConfigDialog --> ColorConfigTab
    ConfigDialog --> AudioConfigTab
    ConfigDialog --> LocationConfigTab
    
    UIMediator --> ConfigDialog
```

Sources: [UIMediator/UIMediator.cpp:1105-1129](), [UIMediator/UIMediator.cpp:1161-1246](), [include/AppConfig.h](), [Suscan/Library.cpp:680-687]()

The configuration system supports both application-wide settings and component-specific configurations, with automatic persistence and the ability to import/export profiles for different signal analysis scenarios.

---

