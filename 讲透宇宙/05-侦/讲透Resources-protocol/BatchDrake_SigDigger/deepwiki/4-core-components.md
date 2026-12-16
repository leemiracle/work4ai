<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 4 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/Application.cpp](App/Application.cpp)
- [Components/MainSpectrum.cpp](Components/MainSpectrum.cpp)
- [UIMediator/UIMediator.cpp](UIMediator/UIMediator.cpp)
- [include/Application.h](include/Application.h)
- [include/MainSpectrum.h](include/MainSpectrum.h)
- [include/UIMediator.h](include/UIMediator.h)

</details>



This page documents SigDigger's main functional components and user interfaces that form the foundation of the application. It covers the primary classes responsible for application lifecycle, UI coordination, spectrum visualization, and component management.

For information about the overall architecture patterns and signal processing pipeline, see [Architecture](#3). For details about building and extending the system, see [Development Guide](#5).

## Application Class - Main Entry Point

The `Application` class serves as the main entry point and top-level coordinator for SigDigger. It inherits from `QMainWindow` and manages the application lifecycle, analyzer instances, and high-level signal routing.

### Application Architecture

```mermaid
graph TB
    App["Application<br/>(QMainWindow)"] --> UIMediator["UIMediator<br/>(UI Coordinator)"]
    App --> Analyzer["Suscan::Analyzer<br/>(Signal Processing)"]
    App --> Scanner["Scanner<br/>(Panoramic Spectrum)"]
    App --> AppUI["AppUI<br/>(UI Structure)"]
    
    UIMediator --> MainSpectrum["MainSpectrum<br/>(Spectrum Display)"]
    UIMediator --> Dialogs["Dialog Windows"]
    UIMediator --> ToolWidgets["Tool Widgets"]
    
    Analyzer --> PSDMessage["PSD Messages"]
    Analyzer --> SourceInfo["Source Info"]
    Analyzer --> StatusMessage["Status Messages"]
    
    App --> DeviceObservable["DeviceObservable<br/>(Device Detection)"]
    DeviceObservable --> DeviceThread["QThread"]
    
    Timer["QTimer (UI Updates)"] --> App
    ConfigTimer["QElapsedTimer (Auto-save)"] --> App
```

The `Application` class manages several key responsibilities:

- **Analyzer Lifecycle**: Creates and manages `Suscan::Analyzer` instances for signal processing
- **UI Coordination**: Instantiates and coordinates with `UIMediator` for all UI operations  
- **Message Routing**: Connects analyzer signals to appropriate UI update slots
- **Device Management**: Handles device discovery and refresh through `DeviceObservable`
- **Configuration**: Manages application-wide configuration loading and saving

Sources: [App/Application.cpp:63-124](), [include/Application.h:52-101]()

### Application State Management

The `Application` class tracks several operational states and manages transitions between them:

| State | Description | Managed Objects |
|-------|-------------|-----------------|
| Initialization | Plugin loading, UI setup | `UIMediator`, `AppUI` |
| Device Discovery | Background device enumeration | `DeviceObservable`, `QThread` |
| Signal Capture | Active signal analysis | `Suscan::Analyzer`, message routing |
| Panoramic Scanning | Wide-band spectrum scanning | `Scanner` instance |
| Configuration | Settings persistence | Auto-save timer, config serialization |

Sources: [App/Application.cpp:358-495](), [App/Application.cpp:772-951]()

## UIMediator - Central UI Coordination

The `UIMediator` class implements the mediator pattern to coordinate all user interface components and maintain application state. It serves as the central hub between the main application, UI widgets, and the signal processing backend.

### UIMediator Component Coordination

```mermaid
graph TB
    UIMediator["UIMediator<br/>(Central Coordinator)"] --> AppConfig["AppConfig<br/>(Configuration)"]
    UIMediator --> MainWindow["QMainWindow<br/>(Main Window)"]
    UIMediator --> AppUI["AppUI<br/>(UI Structure)"]
    
    UIMediator --> Components["UIComponent List<br/>(m_components)"]
    UIMediator --> TabWidgets["TabWidget List<br/>(m_tabWidgets)"]
    UIMediator --> FloatingTabs["FloatingTabWindow Map<br/>(m_floatingTabs)"]
    UIMediator --> Inspectors["InspectionWidget List<br/>(m_inspectors)"]
    
    Components --> ToolWidgets["Tool Widgets"]
    Components --> ToolBarWidgets["ToolBar Widgets"] 
    Components --> UIListeners["UI Listeners"]
    
    UIMediator --> RequestTracker["AnalyzerRequestTracker<br/>(Suscan Requests)"]
    UIMediator --> RemoteControl["RemoteControlServer<br/>(API Server)"]
    UIMediator --> Properties["GlobalProperty<br/>(Property System)"]
    
    UIMediator --> SpectrumAverager["Averager<br/>(PSD Averaging)"]
```

The `UIMediator` maintains several collections to track different types of UI components:

- **UIComponent Management**: Registers, configures, and manages lifecycle of all UI components
- **Tab System**: Handles both docked tabs and floating windows for multi-document interface
- **Inspector Management**: Coordinates signal inspection widgets and their communication with analyzers
- **Factory Integration**: Uses factory patterns to dynamically create widgets and components

Sources: [UIMediator/UIMediator.cpp:172-234](), [include/UIMediator.h:129-141]()

### UIMediator State Transitions

```mermaid
stateDiagram-v2
    [*] --> INVALID
    INVALID --> HALTED : "Initial State"
    HALTED --> RUNNING : "captureStart()"
    RUNNING --> HALTING : "captureEnd()"
    HALTING --> HALTED : "Analyzer Stopped"
    RUNNING --> RESTARTING : "Profile Change"
    RESTARTING --> HALTED : "Restart Complete"
    HALTED --> RUNNING : "Auto-restart"
    
    note left of RUNNING : "m_analyzer != nullptr"
    note left of HALTED : "m_analyzer == nullptr"
```

The `UIMediator::State` enum defines the application's operational modes and ensures proper coordination between UI state and analyzer lifecycle.

Sources: [include/UIMediator.h:55-61](), [UIMediator/UIMediator.cpp:824-867]()

## MainSpectrum - Spectrum Visualization

The `MainSpectrum` class provides the primary frequency-domain visualization component, including both spectrum display and waterfall plot functionality. It manages frequency controls, filtering, and real-time spectrum updates.

### MainSpectrum Component Structure

```mermaid
graph TB
    MainSpectrum["MainSpectrum<br/>(QWidget)"] --> UI["Ui::MainSpectrum<br/>(UI Layout)"]
    MainSpectrum --> Waterfall["AbstractWaterfall<br/>(m_wf)"]
    MainSpectrum --> BookmarkSource["SuscanBookmarkSource<br/>(m_bookmarkSource)"]
    MainSpectrum --> FATs["FrequencyAllocationTable Vector<br/>(m_FATs)"]
    
    UI --> FCLcd["fcLcd<br/>(Center Frequency)"]
    UI --> LNBLcd["lnbLcd<br/>(LNB Frequency)"]
    UI --> LOLcd["loLcd<br/>(Local Oscillator)"]
    UI --> Splitter["QSplitter<br/>(Main/Tools)"]
    UI --> MultiToolBox["MultiToolBox<br/>(Side Panel)"]
    
    Waterfall --> GLWaterfall["GLWaterfall<br/>(OpenGL)"]
    Waterfall --> ClassicWaterfall["Waterfall<br/>(Classic)"]
    
    MultiToolBox --> ToolWidgets["Tool Widgets<br/>(Dynamic)"]
```

The `MainSpectrum` manages several key aspects of spectrum visualization:

- **Frequency Control**: LCD displays for center frequency, LNB offset, and local oscillator tuning
- **Waterfall Display**: Either OpenGL-accelerated or classic waterfall implementation based on configuration
- **Tool Integration**: Side panel with dynamically loaded tool widgets
- **Band Plans**: Frequency allocation tables for regulatory and band plan overlays

Sources: [Components/MainSpectrum.cpp:73-96](), [include/MainSpectrum.h:73-102]()

### MainSpectrum Signal Flow

```mermaid
flowchart TD
    PSDData["PSD Data<br/>(float array)"] --> Feed["feed()<br/>(MainSpectrum)"]
    Feed --> WaterfallCall["WATERFALL_CALL<br/>(setNewFftData)"]
    WaterfallCall --> WfUpdate["Waterfall Update"]
    
    FreqChange["User Frequency Change"] --> FCLcd["fcLcd valueChanged"]
    FCLcd --> OnFreqChanged["onFrequencyChanged()"]
    OnFreqChanged --> SetCenterFreq["setCenterFreq()"]
    SetCenterFreq --> FreqSignal["frequencyChanged(qint64)"]
    
    BWChange["Bandwidth Change"] --> WfBandwidth["onWfBandwidthChanged()"]
    WfBandwidth --> SetFilterBW["setFilterBandwidth()"]
    SetFilterBW --> BWSignal["bandwidthChanged()"]
    
    TimeStamp["struct timeval"] --> SetTimeStamp["setTimeStamp()"]
    SetTimeStamp --> RefreshInfo["refreshInfoText()"]
    RefreshInfo --> InfoUpdate["Info Text Update"]
```

The spectrum component handles real-time data updates and user interactions through a series of signal-slot connections and direct method calls.

Sources: [Components/MainSpectrum.cpp:196-209](), [Components/MainSpectrum.cpp:931-1002]()

## Component Factory System

SigDigger uses a plugin architecture based on factory patterns to dynamically create and manage UI components. This system allows for extensible functionality without modifying core application code.

### Factory Registration and Creation

```mermaid
graph TB
    Singleton["Suscan::Singleton<br/>(Factory Registry)"] --> ToolWidgetFactory["ToolWidgetFactory<br/>(Side Panel Tools)"]
    Singleton --> TabWidgetFactory["TabWidgetFactory<br/>(Analysis Tabs)"]
    Singleton --> InspectionWidgetFactory["InspectionWidgetFactory<br/>(Signal Inspectors)"]
    Singleton --> SourceConfigWidgetFactory["SourceConfigWidgetFactory<br/>(Source Config Pages)"]
    Singleton --> ToolBarWidgetFactory["ToolBarWidgetFactory<br/>(Toolbar Widgets)"]
    Singleton --> UIListenerFactory["UIListenerFactory<br/>(Background Listeners)"]
    
    ToolWidgetFactory --> AudioWidgetFactory["AudioWidgetFactory"]
    ToolWidgetFactory --> SourceWidgetFactory["SourceWidgetFactory"]
    ToolWidgetFactory --> InspToolWidgetFactory["InspToolWidgetFactory"]
    
    InspectionWidgetFactory --> GenericInspectorFactory["GenericInspectorFactory"]
    InspectionWidgetFactory --> RMSInspectorFactory["RMSInspectorFactory"]
    
    Registration["Default/Registration.cpp"] --> Singleton
```

The factory system operates through several phases:

1. **Registration**: Factories register themselves with `Suscan::Singleton` during startup
2. **Discovery**: `UIMediator` queries registered factories during initialization
3. **Creation**: Factories create widget instances on demand
4. **Integration**: Created widgets are integrated into the UI structure

Sources: [UIMediator/UIMediator.cpp:687-733](), [UIMediator/UIMediator.cpp:379-397]()

### Component Lifecycle Management

```mermaid
sequenceDiagram
    participant App as "Application"
    participant UIMediator as "UIMediator"
    participant Factory as "WidgetFactory"
    participant Component as "UIComponent"
    participant Config as "AppConfig"
    
    App->>UIMediator: initSidePanel()
    UIMediator->>Factory: make(mediator)
    Factory->>Component: new Widget()
    Component-->>UIMediator: widget instance
    UIMediator->>UIMediator: registerUIComponent()
    UIMediator->>Config: getComponentConfig()
    UIMediator->>Component: loadSerializedConfig()
    UIMediator->>Component: setState(state, analyzer)
    
    Note over Component: Component Active
    
    App->>UIMediator: shutdown
    UIMediator->>Component: getSerializedConfig()
    UIMediator->>Config: setComponentConfig()
    UIMediator->>UIMediator: unregisterUIComponent()
```

Each UI component follows a standardized lifecycle managed by the `UIMediator`:

- **Creation**: Factory instantiation with mediator reference
- **Registration**: Component added to tracking collections  
- **Configuration**: Deserialization of saved component state
- **Activation**: State synchronization with current analyzer
- **Persistence**: Configuration serialization on shutdown

Sources: [UIMediator/UIMediator.cpp:159-190](), [UIMediator/UIMediator.cpp:1111-1129]()

## Configuration Management Integration

The core components integrate with SigDigger's configuration system to provide persistent settings and state management across application sessions.

### Configuration Component Hierarchy

```mermaid
graph TB
    AppConfig["AppConfig<br/>(Application Settings)"] --> Profile["Source::Config<br/>(Signal Source)"]
    AppConfig --> AnalyzerParams["AnalyzerParams<br/>(Analysis Settings)"]
    AppConfig --> Colors["ColorConfig<br/>(UI Colors)"]
    AppConfig --> GuiConfig["GuiConfig<br/>(GUI Preferences)"]
    AppConfig --> AudioConfig["AudioConfig<br/>(Audio Settings)"]
    AppConfig --> ComponentConfigs["Component Configs<br/>(Per-widget settings)"]
    
    UIMediator --> ConfigContext["configureUIComponent()<br/>(Load Settings)"]
    UIMediator --> SaveContext["saveUIConfig()<br/>(Save Settings)"]
    
    ConfigContext --> ComponentConfigs
    SaveContext --> ComponentConfigs
    
    MainSpectrum --> ColorApplication["setColorConfig()"]
    MainSpectrum --> GuiApplication["setGuiConfig()"]
    
    Colors --> ColorApplication
    GuiConfig --> GuiApplication
```

The configuration system provides several levels of settings persistence:

- **Application Level**: Window geometry, toolbar state, enabled features
- **Component Level**: Individual widget configurations stored by factory name
- **Profile Level**: Signal source parameters and analysis settings
- **UI Preferences**: Color schemes, GUI behavior, display options

Sources: [UIMediator/UIMediator.cpp:1161-1246](), [Components/MainSpectrum.cpp:497-564]()

---

