<!-- source: DeepWiki mcp.deepwiki.com · repo gusmanb/logicanalyzer · page 2 Software Architecture · fetched 2026-11-16 -->

# Software Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore](Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer.c)
- [Software/LogicAnalyzer/LogicAnalyzer.sln](Software/LogicAnalyzer/LogicAnalyzer.sln)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml)
- [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs](Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs)
- [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs)
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs)
- [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs)
- [Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml)

</details>



## Purpose and Scope

This document describes the software architecture of the Logic Analyzer project. It covers the high-level components, their relationships, and how they work together to provide logic analysis capabilities. For information about firmware architecture, see [Firmware Architecture](#3), and for hardware details, see [Hardware Design](#4).

## Overview

The Logic Analyzer software is a cross-platform desktop application built using Avalonia UI framework and .NET. It provides a graphical interface for configuring, capturing, visualizing, and analyzing digital signals from the hardware. The application supports multiple operating systems (Windows, Linux, macOS) and can work with different hardware configurations, including single-device, multi-device, and emulated modes.

```mermaid
graph TD
    subgraph "User Interface Layer"
        direction LR
        MainWindow["MainWindow"]
        SampleViewer["SampleViewer"]
        ChannelViewer["ChannelViewer"]
        SampleMarker["SampleMarker"]
        AnnotationsViewer["AnnotationsViewer"]
        CaptureDialog["CaptureDialog"]
    end

    subgraph "Protocol Analysis Layer"
        SigrokManager["SigrokDecoderManager"]
        SigrokProvider["SigrokProvider"]
    end

    subgraph "Driver Layer"
        DriverBase["AnalyzerDriverBase"]
        SingleDriver["LogicAnalyzerDriver"]
        MultiDriver["MultiAnalyzerDriver"]
        EmulatedDriver["EmulatedAnalyzerDriver"]
    end

    MainWindow --> SampleViewer
    MainWindow --> ChannelViewer
    MainWindow --> SampleMarker
    MainWindow --> AnnotationsViewer
    MainWindow --> CaptureDialog
    MainWindow --> SigrokManager
    MainWindow --> DriverBase

    SigrokManager --> SigrokProvider
    DriverBase --> SingleDriver
    DriverBase --> MultiDriver
    DriverBase --> EmulatedDriver
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:34-157]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:14-16]()
- [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:16-18]()
- [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs:10-12]()
- [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:8-11]()

## Application Architecture

The application follows a layered architecture with a clear separation of concerns:

1. **User Interface Layer**: Handles user interaction and visualization
2. **Protocol Analysis Layer**: Manages protocol decoding
3. **Driver Layer**: Abstracts hardware communication

### Main Application Structure

The main application window (`MainWindow`) serves as the central coordinator for all components:

```mermaid
classDiagram
    class MainWindow {
        -AnalyzerDriverBase driver
        -CaptureSession session
        -SigrokProvider decoderProvider
        +Initialize()
        +RefreshPorts()
        +StartCapture()
        +StopCapture()
        +ProcessData()
    }

    class SampleViewer {
        +VisibleSamples: int
        +FirstSample: int
        +BeginUpdate()
        +EndUpdate()
        +InvalidateVisual()
    }

    class ChannelViewer {
        +Channels: AnalyzerChannel[]
        +UpdateChannelVisibility()
        +event ChannelClick
        +event ChannelVisibilityChanged
    }

    class SampleMarker {
        +event RegionCreated
        +event RegionDeleted
        +event MeasureSamples
        +event SamplesCopied
        +event SamplesPasted
    }

    class AnnotationsViewer {
        +AddAnnotationsGroup()
        +ClearAnnotations()
        +BeginUpdate()
        +EndUpdate()
    }

    class SigrokDecoderManager {
        +Initialize(SigrokProvider)
        +event DecodingComplete
    }

    MainWindow --> SampleViewer
    MainWindow --> ChannelViewer
    MainWindow --> SampleMarker
    MainWindow --> AnnotationsViewer
    MainWindow --> SigrokDecoderManager
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:36-157]()
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:1-156]()

### Driver Architecture

The driver system is designed to be flexible and extensible, supporting different hardware configurations:

```mermaid
classDiagram
    class AnalyzerDriverBase {
        <<abstract>>
        +DeviceVersion: string
        +MaxFrequency: int
        +ChannelCount: int
        +BufferSize: int
        +IsCapturing: bool
        +event CaptureCompleted
        +StartCapture(CaptureSession)
        +StopCapture()
        +GetLimits(int[])
        +GetCaptureMode(int[])
    }

    class LogicAnalyzerDriver {
        -isNetwork: bool
        -channelCount: int
        -maxFrequency: int
        -bufferSize: int
        +IsNetwork: bool
        -InitSerialPort()
        -InitNetwork()
        -ReadCapture()
        -ExtractSamples()
    }

    class MultiAnalyzerDriver {
        -connectedDevices: LogicAnalyzerDriver[]
        -SplitChannelsPerDevice()
        -Dev_CaptureCompleted()
    }

    class EmulatedAnalyzerDriver {
        -deviceCount: int
        -channelCount: int
    }

    AnalyzerDriverBase <|-- LogicAnalyzerDriver
    AnalyzerDriverBase <|-- MultiAnalyzerDriver
    AnalyzerDriverBase <|-- EmulatedAnalyzerDriver
```

Sources:
- [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:10-184]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:15-827]()
- [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:17-410]()
- [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs:10-99]()

## Core Components

### Main Window Controller

The `MainWindow` class serves as the application's main controller, coordinating between user interface components and the hardware driver system. It manages:

1. Connection to hardware devices
2. Capture configuration and execution
3. Signal visualization and navigation
4. Protocol analysis integration

```mermaid
flowchart TD
    subgraph "Main Window"
        direction TB
        UIControls["UI Controls<br>(Buttons, Menus)"]
        DeviceConnection["Device Connection<br>Management"]
        CaptureControl["Capture Control"]
        DataVisualizer["Data Visualization<br>Coordination"]
    end

    UIControls --> DeviceConnection
    UIControls --> CaptureControl
    DeviceConnection --> CaptureControl
    CaptureControl --> DataVisualizer
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:60-157]()
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:11-156]()

### Hardware Driver System

The driver system provides hardware abstraction through a common interface:

- **AnalyzerDriverBase**: Abstract base class defining the common interface
- **LogicAnalyzerDriver**: Implementation for a single device (serial or network connection)
- **MultiAnalyzerDriver**: Implementation for connecting multiple devices
- **EmulatedAnalyzerDriver**: Implementation for testing without hardware

Key capabilities include:
- Device connection management
- Capture configuration and control
- Data retrieval from devices

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant Driver as AnalyzerDriverBase
    participant Device as Hardware

    MW->>Driver: connect()
    Driver->>Device: establishConnection()
    Device-->>Driver: connectionStatus
    Driver-->>MW: deviceInfo

    MW->>Driver: StartCapture(settings)
    Driver->>Device: configureTrigger()
    Driver->>Device: startCapture()
    Device-->>Driver: captureStarted
    Driver-->>MW: captureInProgress

    Device-->>Driver: captureData
    Driver-->>MW: CaptureCompleted event
```

Sources:
- [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:10-96]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:69-828]()
- [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:69-409]()

### Signal Visualization Components

The signal visualization system consists of several specialized components:

1. **SampleViewer**: Main waveform display showing digital signals
2. **ChannelViewer**: Channel list and configuration panel
3. **SampleMarker**: Handles cursor placement and region selection
4. **AnnotationsViewer**: Displays protocol decoder outputs

These components work together to provide a comprehensive view of the captured data:

```mermaid
graph TD
    subgraph "Visualization Components"
        direction TB
        SampleViewer["SampleViewer<br>(Signal Waveform Display)"]
        ChannelViewer["ChannelViewer<br>(Channel Management)"]
        SampleMarker["SampleMarker<br>(Selection & Measurement)"]
        AnnotationsViewer["AnnotationsViewer<br>(Protocol Decode Display)"]
        SamplePreviewer["SamplePreviewer<br>(Overview Display)"]
    end

    CaptureSession["CaptureSession<br>(Captured Data)"] --> SampleViewer
    CaptureSession --> ChannelViewer
    CaptureSession --> SampleMarker
    CaptureSession --> SamplePreviewer
    
    DecoderResults["Protocol Decoder<br>Results"] --> AnnotationsViewer
    
    UserInteraction["User Interaction<br>(Mouse/Keyboard)"] --> SampleViewer
    UserInteraction --> SampleMarker
    UserInteraction --> ChannelViewer
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:133-156]()
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:71-78]()

### Protocol Analysis System

The protocol analysis system enables decoding of various digital protocols from captured data:

1. **SigrokDecoderManager**: Manages protocol decoders and analysis configuration
2. **SigrokProvider**: Bridge to the Python-based Sigrok protocol decoder system

```mermaid
flowchart LR
    subgraph "Protocol Analysis"
        SigrokManager["SigrokDecoderManager"]
        SigrokProvider["SigrokProvider<br>(Python Bridge)"]
        DecoderModules["Protocol Decoders<br>(Python Modules)"]
    end

    CapturedData["Captured<br>Digital Signals"] --> SigrokManager
    SigrokManager --> SigrokProvider
    SigrokProvider --> DecoderModules
    DecoderModules --> DecodedResults["Decoded<br>Protocol Data"]
    DecodedResults --> AnnotationsViewer["AnnotationsViewer"]
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:41-150]()
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:80-81]()

## Data Flow

The data flow through the system during a capture operation follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant UI as MainWindow
    participant Dialog as CaptureDialog
    participant Driver as AnalyzerDriverBase
    participant Device as Hardware
    participant Viewer as SampleViewer
    participant Decoder as SigrokDecoderManager

    User->>UI: Click "Capture"
    UI->>Dialog: Show CaptureDialog
    User->>Dialog: Configure settings
    Dialog-->>UI: Return CaptureSession
    UI->>Driver: StartCapture(session)
    Driver->>Device: Send capture command
    Device-->>Driver: Capture started
    Driver-->>UI: Update status

    Note over Device: Device captures data

    Device-->>Driver: Send captured data
    Driver-->>UI: CaptureCompleted event
    UI->>Viewer: Update with captured data
    UI->>Decoder: Process for protocols
    Decoder-->>UI: DecodingComplete event
    UI->>User: Display results
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:272-325]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:272-327]()

### Capture Session Lifecycle

The capture process is managed through a `CaptureSession` object that contains:

1. Configuration parameters for the capture
2. Channel definitions and data
3. Trigger settings
4. Sample data after capture completes

```mermaid
stateDiagram-v2
    [*] --> ConfigureCapture
    ConfigureCapture --> DeviceReady
    DeviceReady --> Capturing
    Capturing --> ProcessingData
    Capturing --> Aborted
    ProcessingData --> DisplayResults
    Aborted --> [*]
    DisplayResults --> [*]

    state ConfigureCapture {
        SetChannels --> SetTrigger
        SetTrigger --> SetSampleCount
    }

    state ProcessingData {
        ExtractChannels --> AnalyzeProtocols
    }

    state DisplayResults {
        UpdateWaveforms --> EnableMeasurement
    }
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:65-90]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:272-327]()

## Cross-Platform Architecture

The Logic Analyzer application is designed to run on multiple platforms:

```mermaid
graph TD
    subgraph "Cross-Platform Architecture"
        direction TB
        CoreLogic["Core Application Logic<br>(.NET)"]
        AvaloniaUI["Avalonia UI Framework"]
        SharedDriver["Driver System"]
    end

    CoreLogic --> AvaloniaUI
    CoreLogic --> SharedDriver

    subgraph "Platform-Specific Publish Profiles"
        Windows["Windows<br>(win-x64, win-arm64)"]
        Linux["Linux<br>(linux-x64, linux-arm64)"]
        MacOS["macOS<br>(osx-x64, osx-arm64)"]
    end

    AvaloniaUI --> Windows
    AvaloniaUI --> Linux
    AvaloniaUI --> MacOS
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer.sln:1-49]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml:1-18]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml:1-17]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml:1-17]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml:1-19]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml:1-18]()
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml:1-18]()

## Key Features and Implementation

### Hardware Connection Management

The application detects and manages connections to hardware devices:

```mermaid
flowchart TD
    subgraph "Hardware Connection Management"
        RefreshPorts["RefreshPorts()"]
        OpenDevice["OpenDevice()"]
        GetDeviceInfo["GetDeviceInfo()"]
        MonitorPower["MonitorPowerStatus()"]
    end

    RefreshPorts --> |"Enumerate Serial Ports"| DetectedDevices["Detected Devices"]
    RefreshPorts --> |"Scan Network"| NetworkDevices["Network Devices"]
    DetectedDevices --> OpenDevice
    NetworkDevices --> OpenDevice
    OpenDevice --> |"Create Driver Instance"| Driver["LogicAnalyzerDriver"]
    Driver --> GetDeviceInfo
    Driver --> MonitorPower
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:147-148]()
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:70-213]()

### Protocol Decoding System

Protocol analysis is integrated through Sigrok decoders:

```mermaid
graph TD
    subgraph "Protocol Analysis System"
        SigrokManager["SigrokDecoderManager"]
        SigrokInit["Initialize()"]
        AddDecoder["AddDecoder()"]
        RunDecoder["RunAnalysis()"]
    end

    subgraph "Python Integration"
        PythonBridge["SigrokProvider"]
        PythonModules["Protocol Decoder Modules"]
    end

    SampleData["Captured Samples"] --> SigrokManager
    SigrokManager --> SigrokInit
    SigrokInit --> PythonBridge
    SigrokManager --> AddDecoder
    AddDecoder --> PythonModules
    SigrokManager --> RunDecoder
    RunDecoder --> DecodedResults["Decoded Protocol Data"]
    DecodedResults --> Annotations["AnnotationsViewer"]
```

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:149-157]()
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:362-381]()

## Conclusion

The Logic Analyzer software architecture is designed with modularity, extensibility, and cross-platform compatibility in mind. By separating concerns into distinct layers and components, the system can adapt to different hardware configurations and provide advanced analysis capabilities while maintaining a consistent user experience across platforms.

The architecture follows these key principles:
1. Clean separation between UI, analysis logic, and hardware communication
2. Extensible driver system that supports multiple connection types
3. Reusable visualization components
4. Integration with external analysis tools through abstraction layers

This design allows the Logic Analyzer to function as a complete solution for digital signal capture and analysis across a wide range of use cases and platforms.

---

