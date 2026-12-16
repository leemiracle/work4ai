# Page: Logic Analyzer Overview

# Logic Analyzer Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore](Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore)
- [Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json](Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json)
- [Software/LogicAnalyzer/LogicAnalyzer.sln](Software/LogicAnalyzer/LogicAnalyzer.sln)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj)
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
- [Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml)

</details>



This document provides an introduction to the Logic Analyzer project, a complete digital logic analysis system including software, firmware, and hardware design. It explains the system's purpose, key capabilities, and major components. For details on software architecture, see [Software Architecture](#2); for firmware details, see [Firmware Architecture](#3); and for hardware design information, see [Hardware Design](#4).

## What is the Logic Analyzer?

The Logic Analyzer is an open-source project that provides a comprehensive digital signal capture and analysis solution. It enables engineers and hobbyists to capture, visualize, and decode digital signals for debugging and analyzing digital circuits and communication protocols. The project consists of three major components:

1. **Desktop Software** - Cross-platform application for configuring captures, visualizing signals, and analyzing protocols
2. **Firmware** - Runs on Raspberry Pi Pico microcontrollers to perform high-speed signal capture
3. **Hardware Design** - Custom PCB designs with level shifters and connectivity options

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:1-156](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:34-158]()

## System Architecture Overview

The Logic Analyzer system is built using a layered architecture with clear separation between software, firmware, and hardware components.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["Logic Analyzer GUI"]
        CLI["Command Line Tool<br>(CLCapture)"]
    end
    
    subgraph "Software Layer"
        HD["Hardware Driver System"]
        PM["Protocol Analysis<br>(Sigrok Decoders)"]
        SV["Signal Visualization"]
    end
    
    subgraph "Hardware Layer"
        LA["Logic Analyzer Hardware<br>(Raspberry Pi Pico)"]
        SL["StackLink Expansion<br>(Multi-device)"]
    end
    
    GUI --> HD
    CLI --> HD
    HD --> LA
    LA <--> SL
    GUI --> PM
    GUI --> SV
    HD --> SV

    classDef component stroke-width:2px;
    class GUI,CLI,HD,PM,SV,LA,SL component;
```

**Architecture Diagram: Main System Components**

Sources: [Software/LogicAnalyzer/LogicAnalyzer.sln:1-48](), [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:1-71]()

## Key Features

The Logic Analyzer provides a comprehensive set of features for digital signal analysis:

| Feature | Description |
|---------|-------------|
| Multi-channel capture | Support for capturing multiple digital signals simultaneously |
| Configurable triggers | Various trigger modes including edge detection and pattern matching |
| Protocol decoding | Built-in protocol analyzers for common digital protocols (I²C, SPI, UART, etc.) |
| Signal measurements | Tools for measuring frequency, pulse width, duty cycle, and timing relationships |
| Cross-platform | Software runs on Windows, Linux, and macOS |
| Multi-device support | Ability to connect multiple analyzer devices for more channels |
| WiFi connectivity | Optional wireless connection to analyzer hardware |
| Sample editing | Tools for editing, shifting, and manipulating captured signals |
| Data export | Export capabilities for further analysis in other tools |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:1-156](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:58-146]()

## Software Components

The software layer consists of multiple components that work together to provide the logic analyzer functionality.

```mermaid
graph TD
    subgraph "User Interfaces"
        MW["MainWindow<br>(Main Application)"]
        CLT["CLCapture<br>(Command Line Tool)"]
    end
    
    subgraph "Core Components"
        SD["SharedDriver<br>(Hardware Abstraction)"]
        SV["SampleViewer<br>(Signal Display)"]
        CV["ChannelViewer<br>(Channel Management)"]
        SM["SampleMarker<br>(Selection & Measurement)"]
    end
    
    subgraph "Protocol Analysis"
        SGM["SigrokDecoderManager"]
        SGP["SigrokProvider<br>(Python Bridge)"]
        PD["Protocol Decoders<br>(Python Modules)"]
    end
    
    subgraph "Driver Implementations"
        LAD["LogicAnalyzerDriver"]
        MAD["MultiAnalyzerDriver"]
        EAD["EmulatedAnalyzerDriver"]
    end
    
    MW --> SD
    CLT --> SD
    SD --> LAD
    SD --> MAD
    SD --> EAD
    MW --> SV
    MW --> CV
    MW --> SM
    MW --> SGM
    SGM --> SGP
    SGP --> PD
    
    classDef component stroke-width:2px;
    class MW,CLT,SD,SV,CV,SM,SGM,LAD,MAD,EAD component;
```

**Software Component Diagram: Main Software Classes and Relationships**

The main application provides a graphical interface for configuring capture settings, visualizing waveforms, and analyzing protocols. It is built using the Avalonia UI framework, making it cross-platform compatible across Windows, Linux, and macOS. The command-line tool provides similar functionality without the graphical interface, for automation and headless operation.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:34-158](), [Software/LogicAnalyzer/LogicAnalyzer.sln:5-18]()

## Firmware Components

The firmware runs on Raspberry Pi Pico microcontrollers and is responsible for the actual signal capture. It uses the Programmable I/O (PIO) feature of the RP2040 microcontroller to capture digital signals at high speeds.

```mermaid
graph TD
    subgraph "Main Firmware Components"
        LAmain["LogicAnalyzer<br>(Main Firmware)"]
        LAcap["LogicAnalyzer_Capture<br>(Data Acquisition)"]
        LApio["PIO Programs<br>(State Machines)"]
        LAwifi["LogicAnalyzer_WiFi<br>(Wireless Connectivity)"]
    end
    
    subgraph "Capture Modes"
        Simple["Simple Edge Trigger"]
        Complex["Complex Pattern Trigger"]
        Fast["Fast Pattern Trigger"]
        Blast["Blast Capture<br>(Maximum Speed)"]
    end
    
    subgraph "Hardware Resources"
        PIO["PIO State Machines"]
        DMA["DMA Channels"]
        PSRAM["Capture Buffer<br>(PSRAM)"]
    end
    
    LAmain --> LAcap
    LAmain --> LApio
    LAmain --> LAwifi
    
    LAcap --> Simple
    LAcap --> Complex
    LAcap --> Fast
    LAcap --> Blast
    
    LApio --> PIO
    LAcap --> DMA
    DMA --> PSRAM
    
    classDef component stroke-width:2px;
    class LAmain,LAcap,LApio,LAwifi,PIO,DMA,PSRAM component;
```

**Firmware Component Diagram: Firmware Structure and Resources**

The firmware implements several capture modes with different triggering capabilities and speed characteristics. It communicates with the software layer via USB or optional WiFi connectivity.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:190-215]()

## Hardware Design

The Logic Analyzer hardware is based on the Raspberry Pi Pico platform with additional circuitry for level shifting and signal conditioning.

```mermaid
graph TD
    subgraph "Hardware Components"
        RPI["Raspberry Pi Pico<br>(RP2040)"]
        LS["Level Shifters<br>(TXU0104PWR)"]
        IC["Input Connectors"]
        TC["Trigger Circuit"]
        VREF["Reference Voltage Selection"]
    end
    
    subgraph "Expansion Options"
        SL["StackLink Connector<br>(Multi-device)"]
    end
    
    RPI -->|"GPIO Pins"| LS
    LS -->|"Level Adjusted"| IC
    VREF -->|"Reference Voltage"| LS
    RPI -->|"Trigger I/O"| TC
    SL -->|"Channel Expansion"| RPI
    
    classDef component stroke-width:2px;
    class RPI,LS,IC,TC,VREF,SL component;
```

**Hardware Design Diagram: Main Hardware Components**

The hardware design includes level shifters to allow safe connection to different voltage levels (3.3V, 5V, etc.) and provides multiple input channels for signal capture.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AnalyzerInfoDialog.axaml.cs]()

## Data Flow During Capture

The following sequence diagram illustrates the data flow during a typical capture operation:

```mermaid
sequenceDiagram
    participant User
    participant UI as "LogicAnalyzer UI"
    participant Driver as "LogicAnalyzerDriver"
    participant Firmware as "Pico Firmware"
    participant PIO as "PIO State Machines"
    participant HW as "Signal Inputs"
    
    User->>UI: Configure capture settings
    UI->>Driver: Start capture (btnCapture_Click)
    Driver->>Firmware: Send capture command
    Firmware->>PIO: Configure state machines
    Firmware->>Firmware: Setup DMA channels
    Firmware->>Driver: CAPTURE_STARTED status
    
    HW->>PIO: Digital signal transitions
    
    loop Until trigger condition met
        PIO->>Firmware: Store pre-trigger data
    end
    
    Note over PIO,Firmware: Trigger detected
    
    loop Post-trigger capture
        PIO->>Firmware: Store post-trigger data
    end
    
    Firmware->>Driver: Send captured data
    Driver->>UI: Process data (Driver_CaptureCompleted)
    UI->>UI: Update visualization
    UI->>UI: Enable signal analysis
```

**Data Flow Diagram: Signal Capture Process**

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:68-76](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:995-1048]()

## Cross-platform Support

The Logic Analyzer software is designed to be cross-platform, with support for:

| Platform | Architecture | Publish Profile |
|----------|--------------|-----------------|
| Windows | x64 | Windows.pubxml |
| Windows | ARM64 | Windows-Arm64.pubxml |
| Linux | x64 | Linux.pubxml |
| Linux | ARM | Linux-Arm.pubxml |
| Linux | ARM64 | Linux-Arm64.pubxml |
| macOS | x64 | MacOSX.pubxml |
| macOS | ARM64 | MacOSX-Arm64.pubxml |

The software is built using the Avalonia UI framework for cross-platform compatibility and .NET for the application logic.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/](), [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:1-71]()

## User Interface Structure

The Logic Analyzer UI is organized into several key areas for efficient signal analysis and manipulation:

```mermaid
graph TD
    subgraph "Main Application Window"
        Menu["Menu Bar<br>(File, Network, Help)"]
        Toolbar["Device Controls<br>(Connect, Capture)"]
        CV["Channel Viewer<br>(Left Panel)"]
        SV["Sample Viewer<br>(Center Panel)"]
        AV["Annotation Viewer<br>(Protocol Decoded Data)"]
        SGM["Sigrok Decoder Manager<br>(Right Panel)"]
        Info["Information Panel<br>(Capture Statistics)"]
        SP["Sample Preview<br>(Bottom Panel)"]
    end
    
    Menu -->|"File Operations"| SV
    Toolbar -->|"Device Control"| SV
    CV -->|"Channel Management"| SV
    SV -->|"Visualizes"| AV
    SGM -->|"Configures Decoders"| AV
    SP -->|"Navigation Aid"| SV
    
    classDef component stroke-width:2px;
    class Menu,Toolbar,CV,SV,AV,SGM,Info,SP component;
```

**UI Structure Diagram: Main Interface Components**

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:1-156]()

## Project Information

The Logic Analyzer is an open-source project hosted on GitHub. The current version as shown in the AboutDialog is 6.0.

| Project Information | Value |
|---------------------|-------|
| Repository | https://github.com/gusmanb/logicanalyzer |
| License | Available at repository (GPL) |
| Developer | Agustín Giménez Bernad |
| Documentation | Available at repository wiki |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml:1-22](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:1-77]()

## Related Wiki Pages

For more detailed information about specific aspects of the Logic Analyzer project, refer to the following wiki pages:

- [Software Architecture](#2) - Details of the software components
- [Main Application UI](#2.1) - Information about the user interface
- [Capturing Data](#2.2) - Guide to capturing and analyzing signals
- [Hardware Driver System](#2.3) - Details of the driver architecture
- [Protocol Analysis](#2.6) - Information about protocol decoders
- [Firmware Architecture](#3) - Details of the firmware components
- [Hardware Design](#4) - Information about the hardware design
- [Developer Guide](#5) - Guide for developers who want to contribute

---

# Page: Software Architecture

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

# Page: Main Application UI

# Main Application UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json](Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json)
- [Software/LogicAnalyzer/LogicAnalyzer/App.axaml](Software/LogicAnalyzer/LogicAnalyzer/App.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSelector.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSelector.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSelector.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSelector.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/ColorPickerDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/ColorPickerDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/ColorPickerDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/ColorPickerDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/SelectedRegionDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/SelectedRegionDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs)

</details>



The Main Application UI serves as the primary interface for the Logic Analyzer software, providing tools to connect to hardware devices, capture digital signals, visualize waveforms, and analyze protocols. This page details the user interface components, their arrangement, and primary interactions. For information about how to configure a capture, see [Capturing Data](#2.2).

## UI Overview

The Logic Analyzer main application presents a comprehensive interface designed for digital signal analysis. The UI is built using the Avalonia UI framework and follows a multi-panel layout that organizes functionality into logical sections.

```mermaid
graph TD
    subgraph "Main Application Window"
        Menu["Menu Bar"]
        Toolbar["Device & Capture Toolbar"]
        subgraph "Main Content Area"
            Channels["Channel Viewer<br>Left Panel"]
            Samples["Sample Viewer<br>Central Panel"]
            Analysis["Analysis Panel<br>Right Panel"]
        end
        Navigation["Sample Navigation<br>Bottom Controls"]
        Preview["Sample Previewer<br>Bottom Panel"]
    end

    Menu --> Toolbar
    Toolbar --> MainContent["Main Content Area"]
    MainContent --> Navigation
    Navigation --> Preview

    class Menu,Toolbar,Channels,Samples,Analysis,Navigation,Preview secondary;
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:1-156]()

## Menu Bar

The menu bar provides access to file operations, network settings, and help resources.

| Menu | Options | Function |
|------|---------|----------|
| File | New | Create a new capture session with emulated data |
| | Open | Open a previously saved capture session |
| | Save | Save the current capture session |
| | Export | Export captured data to CSV format |
| | Exit | Close the application |
| Network settings | Update network settings | Configure device WiFi connectivity options |
| Help | Online documentation | Open the GitHub wiki documentation |
| | About LogicAnalyzer | Display information about the application |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:12-29]()

## Device and Capture Toolbar

The toolbar contains controls for device management and capture operations.

```mermaid
graph LR
    subgraph "Device Controls"
        Refresh["Refresh<br>Button"]
        Ports["Port Selection<br>ComboBox"]
        OpenClose["Open/Close<br>Device Button"]
        DeviceInfo["Device Info<br>Display"]
    end

    subgraph "Capture Controls"
        Repeat["Repeat Last<br>Capture Button"]
        Capture["Capture<br>Button"]
        Abort["Abort<br>Button"]
    end

    Refresh --> Ports
    Ports --> OpenClose
    OpenClose --> DeviceInfo
    DeviceInfo --- Repeat
    Repeat --> Capture
    Capture --> Abort
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:30-56](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:65-69]()

The toolbar is divided into two main sections:

1. **Device Controls** (left side):
   - Refresh button: Updates the list of available devices
   - Port selection dropdown: Shows available ports with device information
   - Open/Close button: Connects to or disconnects from the selected device
   - Device information: Displays the currently connected device

2. **Capture Controls** (right side):
   - Repeat Last Capture: Repeats the most recent capture with the same settings
   - Capture: Opens the capture configuration dialog and initiates a new capture
   - Abort: Cancels an ongoing capture operation

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:65-69](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:161-216]()

## Main Content Area

The main content area is divided into three primary panels, arranged horizontally:

### Channel Viewer (Left Panel)

The Channel Viewer displays a list of all signal channels captured or available for capture. Each channel entry shows:

- Channel number
- Channel name (customizable)
- Channel color (customizable)
- Visibility toggle

Users can click on channel names to customize their colors through a color picker dialog. The eye icon (👁️) at the top of the panel toggles visibility for all channels at once.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:58-76](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:328-348](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSelector.axaml:1-18]()

### Sample Viewer (Central Panel)

The Sample Viewer presents the captured digital signals as waveforms. Each channel appears as a horizontal trace showing high and low states. This component supports:

- Zooming in/out of the signal display
- Panning through the captured data
- Visual markers for trigger positions
- Selection of regions for detailed analysis
- Measurement between points

The Sample Viewer interacts closely with the Sample Marker component to enable region selection and measurement.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:76](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:85-88]()

### Analysis Panel (Right Panel)

The Analysis Panel contains:

1. **Protocol Decoder Manager**:
   - Configures and manages protocol decoders
   - Shows decoder results and annotations

2. **Sample Information Display**:
   - Shows capture parameters:
     - Sampling frequency
     - Total samples
     - Pre-trigger and post-trigger sample counts
     - Channel count
     - Trigger settings
   - Device power status (when applicable)

3. **Samples in Screen Control**:
   - A slider to adjust the zoom level (number of samples visible)

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:79-153](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:350-360]()

## Sample Navigation and Management

```mermaid
graph TD
    subgraph "Navigation Components"
        SampleScroll["Sample Position<br>Scrollbar"]
        ZoomSlider["Samples in Screen<br>Slider"]
        SamplePreviewer["Sample Previewer<br>Overview Panel"]
    end
    
    subgraph "Interaction Methods"
        Scroll["Mouse Scroll<br>Navigation"]
        Keys["Keyboard<br>Shortcuts"]
        CtrlScroll["Ctrl+Scroll<br>Fine Navigation"]
        ShiftScroll["Shift+Scroll<br>Zoom"]
    end
    
    SampleScroll --> SampleViewer["Sample Viewer<br>Display Update"]
    ZoomSlider --> SampleViewer
    SamplePreviewer --> SampleScroll
    
    Scroll --> SampleScroll
    Keys --> SampleScroll
    CtrlScroll --> SampleScroll
    ShiftScroll --> ZoomSlider
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:67-69](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:231-310](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:461-546]()

### Scrollbar

A horizontal scrollbar at the bottom of the window allows navigation through the entire capture buffer. The scroll position corresponds to the first sample shown in the Sample Viewer.

### Sample Previewer

The Sample Previewer appears at the bottom of the window and shows a condensed view of the entire capture, helping with navigation through large captures. It can be:
- Temporarily displayed during hover over the scrollbar
- Pinned to remain visible

### Zoom Control

The "Samples in Screen" slider in the right panel controls the zoom level by adjusting how many samples are visible in the Sample Viewer at once. Zooming can also be done using:
- Shift+Mouse wheel over the Sample Viewer
- Direct slider adjustment

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:255-282](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:350-360]()

## Key UI Interactions

### Connecting to Devices

```mermaid
sequenceDiagram
    participant User
    participant UI as "Main Window"
    participant Driver as "Device Driver"
    participant Device as "Logic Analyzer Hardware"
    
    User->>UI: Click "Refresh"
    UI->>Driver: RefreshPorts()
    Driver-->>UI: Return available ports
    UI->>UI: Update ports dropdown
    
    User->>UI: Select port from dropdown
    User->>UI: Click "Open device"
    UI->>Driver: OpenDevice(port)
    Driver->>Device: Connect and initialize
    Device-->>Driver: Return device info
    Driver-->>UI: DeviceConnected event
    UI->>UI: Update device info display
    UI->>UI: Enable capture buttons
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:147-147](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:65-66]()

### Initiating a Capture

1. Click the "Capture" button in the toolbar
2. Configure capture settings in the dialog (channels, frequency, trigger)
3. Start the capture
4. The UI updates to show capture progress
5. When complete, the captured waveforms appear in the Sample Viewer

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:68](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:996-1159]()

### Working with Regions

The Sample Marker component allows selection of regions within the captured data for analysis:

1. Click and drag in the Sample Marker area to create a region
2. Right-click on a region to access context menu options:
   - Measure region
   - Delete region
   - Set region properties (name, color)
   - Cut/copy samples
   - Export region

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:71-81](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:549-919]()

## Class Structure

The Main Window implementation consists of several interconnected components:

```mermaid
classDiagram
    class MainWindow {
        -AnalyzerDriverBase driver
        -CaptureSession session
        -SigrokProvider decoderProvider
        +Initialize()
        +RefreshPorts()
        +UpdateSamplesInDisplay()
    }
    
    class SampleViewer {
        -int FirstSample
        -int VisibleSamples
        -int PreSamples
        +BeginUpdate()
        +EndUpdate()
    }
    
    class ChannelViewer {
        -CaptureChannel[] Channels
        +UpdateChannelVisibility()
        +ChannelClick event
    }
    
    class SampleMarker {
        +RegionCreated event
        +RegionDeleted event
        +MeasureSamples event
    }
    
    class SigrokDecoderManager {
        +Initialize(SigrokProvider)
        +DecodingComplete event
    }
    
    class AnnotationViewer {
        +AddAnnotationsGroup()
        +ClearAnnotations()
    }
    
    MainWindow --> SampleViewer
    MainWindow --> ChannelViewer
    MainWindow --> SampleMarker
    MainWindow --> SigrokDecoderManager
    MainWindow --> AnnotationViewer
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:36-58](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:133-142]()

## UI Components Relationship

The following diagram illustrates how different UI components interact with each other to provide a cohesive user experience:

```mermaid
graph TD
    subgraph "Main Window"
        MenuBar["Menu Bar"]
        Toolbar["Device/Capture Toolbar"]
        
        subgraph "Content Area"
            ChannelViewer["ChannelViewer<br>Channel List/Properties"]
            SampleViewer["SampleViewer<br>Waveform Display"]
            SampleMarker["SampleMarker<br>Selection/Regions"]
            SigrokManager["SigrokDecoderManager<br>Protocol Analysis"]
            AnnotationViewer["AnnotationViewer<br>Decoded Data Display"]
            InfoPanel["Information Panel<br>Capture Details"]
        end
        
        Navigation["Navigation Controls"]
        SamplePreviewer["SamplePreviewer<br>Overview"]
    end
    
    SampleMarker --> SampleViewer
    SampleMarker --> AnnotationViewer
    ChannelViewer --> SampleViewer : "Updates channel visibility"
    SigrokManager --> AnnotationViewer : "Provides decoded data"
    Navigation --> SampleViewer : "Controls view position"
    Navigation --> SamplePreviewer : "Updates preview position"
    SamplePreviewer --> Navigation : "Allows quick navigation"
    Toolbar --> ContentArea : "Initiates captures"
    
    class MenuBar,Toolbar,Navigation,SamplePreviewer secondary
    class ChannelViewer,SampleViewer,SampleMarker,SigrokManager,AnnotationViewer,InfoPanel primary
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:133-142](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:362-381]()

## Keyboard Navigation

The application provides keyboard shortcuts for efficient navigation through captured data:

| Shortcut | Function |
|----------|----------|
| Ctrl+Left | Move left by 10% of visible samples |
| Ctrl+Right | Move right by 10% of visible samples |
| Ctrl+Up | Move forward by one screen of samples |
| Ctrl+Down | Move backward by one screen of samples |
| Shift+Left | Move left by one sample |
| Shift+Right | Move right by one sample |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:461-546]()

## Additional Features

### Color Customization
Channels can be color-coded by clicking on channel names in the Channel Viewer, which opens a color picker dialog.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:383-412](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/ColorPickerDialog.axaml:1-19]()

### Device Information
Clicking the info icon next to the connected device displays detailed information about the analyzer hardware.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:218-229]()

### Sample Measurement
Select a region in the Sample Marker area and choose "Measure" to analyze signal characteristics such as frequency, pulse width, and timing.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:902-920]()

---

# Page: Capturing Data

# Capturing Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer_V2/.vscode/settings.json](Firmware/LogicAnalyzer_V2/.vscode/settings.json)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj.user)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs)

</details>



## Purpose and Scope

This document explains how to configure and execute data capture operations using the Logic Analyzer application. It covers the process of setting up capture parameters, running a capture, and understanding the various capture modes. For information about visualizing and analyzing the captured data, see [Signal Visualization](#2.5) and [Protocol Analysis](#2.6).

## Capture Workflow Overview

The typical workflow for capturing digital signals follows these steps:

```mermaid
flowchart TD
    Start[Start] --> OpenDevice["Open Device"]
    OpenDevice --> ConfigCapture["Configure Capture Settings"]
    ConfigCapture --> StartCapture["Start Capture"]
    StartCapture --> WaitTrigger["Wait For Trigger"]
    WaitTrigger --> CaptureData["Capture Data"]
    CaptureData --> ProcessData["Process Data"]
    ProcessData --> DisplayResults["Display Results"]
    
    WaitTrigger -->|Abort| AbortCapture["Abort Capture"]
    AbortCapture --> Start
    
    DisplayResults --> RepeatCapture["Repeat Capture?"]
    RepeatCapture -->|"Yes"| StartCapture
    RepeatCapture -->|"No"| End[End]
    
    classDef process rect,rounded
    class Start,End circle
    class ConfigCapture,WaitTrigger,CaptureData,ProcessData process
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:68-69](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:995-1056]()

## Configuring Capture Settings

Capture configuration is managed through the CaptureDialog, which provides a comprehensive interface for setting up all aspects of a data capture operation.

### Opening the Capture Dialog

The capture dialog is opened when clicking the "Capture" button in the main window, which triggers the `btnCapture_Click` event handler.

```mermaid
sequenceDiagram
    participant User
    participant MainWindow as "MainWindow"
    participant CaptureDialog as "CaptureDialog"
    participant Driver as "AnalyzerDriverBase"
    
    User->>MainWindow: Click "Capture" button
    MainWindow->>CaptureDialog: Create dialog
    MainWindow->>CaptureDialog: Initialize(driver)
    CaptureDialog->>Driver: GetLimits()
    Driver-->>CaptureDialog: Return hardware capabilities
    CaptureDialog->>User: Display settings UI
    User->>CaptureDialog: Configure settings
    User->>CaptureDialog: Click "Accept"
    CaptureDialog->>CaptureDialog: Create CaptureSession
    CaptureDialog-->>MainWindow: Return settings
    MainWindow->>Driver: ConfigureCapture(settings)
    MainWindow->>Driver: StartCapture()
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:68-69](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:127-137]()

### Core Capture Parameters

The CaptureDialog allows configuring the following essential parameters:

| Parameter | Description | Constraints |
|-----------|-------------|-------------|
| Frequency | Sampling rate in Hz | Min: driver.MinFrequency, Max: driver.MaxFrequency |
| Pre-trigger samples | Number of samples to capture before the trigger event | Min/Max depends on hardware and channel count |
| Post-trigger samples | Number of samples to capture after the trigger event | Min/Max depends on hardware and channel count |
| Channels | Which input channels to capture | At least one channel must be enabled |
| Trigger type | Edge, Pattern, Blast, etc. | Determines other available settings |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:163-169](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml:14-29]()

### Channel Selection

The `CaptureDialog` dynamically generates channel selectors based on the hardware's capabilities:

```mermaid
graph TD
    subgraph "Channel Selection UI"
        ChannelSelectors["ChannelSelector[] captureChannels"]
        SelectAll["Select All Button"]
        SelectNone["Select None Button"]
        InvertSelection["Invert Selection Button"]
        ChannelControls["Individual Channel Controls"]
    end
    
    subgraph "Data Structures"
        SelectedChannels["Selected Channels"]
        CaptureSession["CaptureSession.CaptureChannels"]
    end
    
    ChannelSelectors --> ChannelControls
    SelectAll --> ChannelSelectors
    SelectNone --> ChannelSelectors
    InvertSelection --> ChannelSelectors
    ChannelControls --> SelectedChannels
    SelectedChannels --> CaptureSession
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:200-269](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:442-448]()

### Trigger Configuration

The Logic Analyzer supports several trigger modes:

1. **Edge Trigger**: Triggers on a rising or falling edge on a selected channel
2. **Pattern Trigger**: Triggers on a specific bit pattern across multiple channels
3. **Fast Pattern Trigger**: Optimized pattern matching for up to 5 channels
4. **Blast Mode**: Maximum-speed capture without trigger waiting

```mermaid
graph TD
    subgraph "Trigger Configuration"
        TriggerType["Select Trigger Type"]
        
        subgraph "Edge Trigger"
            EdgeChannel["Select Channel"]
            EdgePolarity["Positive/Negative Edge"]
        end
        
        subgraph "Pattern Trigger"
            PatternBase["First Channel"]
            PatternValue["Bit Pattern (0/1)"]
            FastPatternOption["Fast Pattern Option"]
        end
        
        subgraph "Blast Mode"
            BlastFrequency["Fixed Maximum Frequency"]
            NoPreSamples["Pre-samples = 0"]
        end
    end
    
    TriggerType -->|"Edge"| EdgeChannel
    TriggerType -->|"Pattern"| PatternBase
    TriggerType -->|"Blast"| BlastFrequency
    
    EdgeChannel --> EdgePolarity
    PatternBase --> PatternValue
    PatternValue --> FastPatternOption
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:603-626](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml:37-109]()

### Burst Mode

Burst mode allows capturing multiple trigger events in sequence:

- **Burst Count**: Number of consecutive triggers to capture
- **Measure Delays**: Option to measure timing between burst events

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:458-459](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml:92-98]()

### Blast Mode

Blast mode is a special high-speed capture mode with the following characteristics:

- Uses maximum possible sampling frequency
- No pre-trigger samples (captures only after trigger)
- Burst mode is disabled
- Optimized for maximum throughput

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:628-695](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml:94]()

### Driver-Specific Constraints

The CaptureDialog dynamically adjusts available options based on the connected hardware:

- Different driver types (Single, Multi, Emulated) have different capabilities
- Available sample counts and frequencies depend on the number of selected channels
- The dialog queries hardware limits via `driver.GetLimits()`

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:171-192](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:324-344]()

## Executing a Capture

Once capture settings are configured, the main window initiates the capture operation using the driver interface.

```mermaid
graph LR
    subgraph "MainWindow"
        btnCapture["btnCapture.Click"]
        btnAbort["btnAbort.Click"]
        btnRepeat["btnRepeat.Click"]
        Driver_CaptureCompleted["Driver_CaptureCompleted Event"]
    end
    
    subgraph "AnalyzerDriverBase"
        ConfigureCapture["ConfigureCapture()"]
        StartCapture["StartCapture()"]
        AbortCapture["AbortCapture()"]
        CaptureEventArgs["CaptureEventArgs"]
    end
    
    subgraph "CaptureSession"
        Settings["Capture Settings"]
        Samples["Captured Samples"]
    end
    
    btnCapture --> ConfigureCapture
    ConfigureCapture --> Settings
    btnCapture --> StartCapture
    btnAbort --> AbortCapture
    btnRepeat --> StartCapture
    StartCapture --> CaptureEventArgs
    CaptureEventArgs --> Driver_CaptureCompleted
    Driver_CaptureCompleted --> Samples
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:68-70](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:995-1056]()

### Starting a Capture

When the user clicks the "Capture" button, the application:

1. Gets capture settings from the CaptureDialog
2. Configures the driver with these settings
3. Starts the capture operation
4. Updates the UI to show capture status

During capture, the "Abort" button becomes enabled, allowing the user to stop the capture operation.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:52-54](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:52-54]()

### Repeating Previous Captures

The "Repeat last capture" button allows re-running the previous capture with the same settings without going through the configuration dialog again. This is useful for capturing intermittent signals or when making adjustments to the device under test.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:67](), [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:52]()

## Processing Captured Data

After a successful capture, the Logic Analyzer processes and displays the captured data:

```mermaid
flowchart TD
    CaptureCompleted["Driver_CaptureCompleted Event"] --> ProcessSamples["Process Raw Samples"]
    ProcessSamples --> UpdateChannelViewer["Update Channel Viewer"]
    ProcessSamples --> UpdateSampleViewer["Update Sample Viewer"]
    ProcessSamples --> UpdatePreViewer["Update Sample Previewer"]
    ProcessSamples --> InitSampleMarker["Initialize Sample Marker"]
    ProcessSamples --> UpdateInfoPanel["Update Information Panel"]
    
    UpdateSampleViewer --> AdjustDisplay["Adjust Display Position to Trigger"]
    
    subgraph "Sample Display Components"
        UpdateChannelViewer
        UpdateSampleViewer
        UpdatePreViewer
        InitSampleMarker
        AdjustDisplay
    end
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:995-1056]()

### Capture Completion

When the capture is completed, the `Driver_CaptureCompleted` event handler:

1. Processes the captured data
2. Updates all display components
3. Positions the view around the trigger point for optimal viewing
4. Enables analysis features like protocol decoders

If the capture fails, an error message is displayed instead.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml.cs:995-1056]()

### Data Visualization

Once data is captured, it's displayed in multiple views:

- **Channel Viewer**: Shows channel names and allows toggling visibility
- **Sample Viewer**: Main waveform display
- **Sample Previewer**: Overview of the entire capture
- **Sample Marker**: Allows selecting regions and measurements

For detailed information on working with captured data, see [Signal Visualization](#2.5).

Sources: [Software/LogicAnalyzer/LogicAnalyzer/MainWindow.axaml:73-77]()

## Advanced Capture Techniques

### Multi-Device Captures

When using multiple analyzer devices (through the MultiAnalyzerDriver), the application adjusts the available capture options:

- Pattern trigger becomes the only available trigger type
- The UI adapts to show only relevant controls

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:171-192]()

### Emulated Captures

The Logic Analyzer can operate in an emulated mode without hardware:

- Creates sample data for testing or demonstrations
- Simplified trigger options
- Useful for learning the software or preparing analysis techniques

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:185-191]()

### Jitter Considerations

The dialog provides feedback about timing accuracy (jitter) for the selected frequency:

- Green indicator: Less than 1% jitter
- Yellow indicator: 1-10% jitter
- Red indicator: More than 10% jitter

This helps users select optimal sampling frequencies for their measurements.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:104-126](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml:18-20]()

## Saving and Loading Capture Settings

The application automatically remembers the last used settings for each driver type. These settings are stored in a configuration file and automatically loaded when the CaptureDialog opens.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:346-437](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CaptureDialog.axaml.cs:571-572]()

---

# Page: Hardware Driver System

# Hardware Driver System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer.c)
- [Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs](Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs)
- [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs](Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs)
- [Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs](Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs)
- [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs)
- [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs)
- [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs](Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs)

</details>



## Purpose and Scope

The Hardware Driver System in the Logic Analyzer project provides a uniform interface for communicating with logic analyzer hardware devices. This system handles device detection, connection establishment, capture configuration, data acquisition, and device control. It supports various connection methods (serial and network), different device types (single and multi-device setups), and provides emulation capabilities for development and testing.

For information about configuring and executing captures, see [Capturing Data](#2.2).

Sources: [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs](), [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs]()

## Driver Architecture

The driver system uses an inheritance hierarchy to provide common functionality while allowing specialized implementations for different connection scenarios.

```mermaid
classDiagram
    class AnalyzerDriverBase {
        <<abstract>>
        +DeviceVersion: string
        +MaxFrequency: int
        +ChannelCount: int
        +BufferSize: int
        +IsCapturing: bool
        +StartCapture(CaptureSession): CaptureError
        +StopCapture(): bool
        +GetCaptureMode(int[]): CaptureMode
        +GetLimits(int[]): CaptureLimits
    }
    
    class LogicAnalyzerDriver {
        -isNetwork: bool
        -sp: SerialPort
        -tcpClient: TcpClient
        +LogicAnalyzerDriver(string)
        -InitSerialPort(string, int)
        -InitNetwork(string)
        -ReadCapture(CaptureSession, int, CaptureMode, Action)
    }
    
    class MultiAnalyzerDriver {
        -connectedDevices: LogicAnalyzerDriver[]
        +MultiAnalyzerDriver(string[])
        -SplitChannelsPerDevice(int[]): int[][]
    }
    
    class EmulatedAnalyzerDriver {
        -deviceCount: int
        +EmulatedAnalyzerDriver(int)
    }
    
    AnalyzerDriverBase <|-- LogicAnalyzerDriver
    AnalyzerDriverBase <|-- MultiAnalyzerDriver
    AnalyzerDriverBase <|-- EmulatedAnalyzerDriver
```

The driver system consists of the following main components:

1. **AnalyzerDriverBase**: An abstract class defining the common interface for all driver implementations
2. **LogicAnalyzerDriver**: Handles connections to a single device via serial port or network
3. **MultiAnalyzerDriver**: Manages multiple devices for expanded channel capacity
4. **EmulatedAnalyzerDriver**: Simulates hardware for testing without physical devices

Sources: [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:10-186](), [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:15-827](), [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:17-410](), [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs:10-99]()

## Driver Interface

All driver implementations share a common interface defined by `AnalyzerDriverBase` which provides properties, methods, and events for interacting with logic analyzer hardware.

### Common Properties

| Property | Type | Description |
|----------|------|-------------|
| DeviceVersion | string | Version identifier of the connected device |
| MaxFrequency | int | Maximum sampling frequency in Hz |
| MinFrequency | int | Minimum sampling frequency in Hz |
| ChannelCount | int | Number of available input channels |
| BufferSize | int | Size of the capture buffer in bytes |
| IsCapturing | bool | Indicates if a capture is in progress |
| DriverType | AnalyzerDriverType | Type of driver (Serial, Network, Multi, Emulated) |

### Common Methods

| Method | Description |
|--------|-------------|
| StartCapture(CaptureSession, callback) | Begins a new capture with specified parameters |
| StopCapture() | Halts an ongoing capture operation |
| EnterBootloader() | Puts the device into bootloader mode for firmware updates |
| GetCaptureMode(int[] channels) | Determines optimal capture mode based on channel selection |
| GetLimits(int[] channels) | Calculates sample buffer limits based on channel selection |
| GetDeviceInfo() | Returns comprehensive device capabilities |
| SendNetworkConfig(...) | Configures WiFi settings on supported devices |

### Events

| Event | Description |
|-------|-------------|
| CaptureCompleted | Raised when a capture operation finishes (success or failure) |

Sources: [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:12-94]()

## Single Device Driver

The `LogicAnalyzerDriver` class implements the driver for a single physical or network-connected logic analyzer device.

### Initialization and Connection

The driver supports two connection methods:

1. **Serial Connection**: Direct USB connection to the device
   - Initialized with a COM port name (e.g., "COM3")
   - Uses the serial port for command and data transmission

2. **Network Connection**: TCP/IP connection to a WiFi-enabled device
   - Initialized with IP address and port (e.g., "192.168.1.100:5555")
   - Uses TCP sockets for command and data transmission

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Driver as "LogicAnalyzerDriver"
    participant Hardware as "Logic Analyzer Device"
    
    App->>Driver: LogicAnalyzerDriver("COM3")
    alt Serial Connection
        Driver->>Driver: InitSerialPort("COM3", 115200)
        Driver->>Hardware: Create serial connection
    else Network Connection
        Driver->>Driver: InitNetwork("192.168.1.100:5555")
        Driver->>Hardware: Create TCP connection
    end
    
    Driver->>Hardware: Send ID request
    Hardware->>Driver: Device version
    Hardware->>Driver: Maximum frequency
    Hardware->>Driver: Blast frequency
    Hardware->>Driver: Buffer size
    Hardware->>Driver: Channel count
    
    App->>Driver: GetDeviceInfo()
    Driver->>App: AnalyzerDeviceInfo
```

During initialization, the driver queries the device for its capabilities:
- Device version
- Maximum sampling frequency
- Buffer size
- Channel count
- Other device-specific parameters

Sources: [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:70-213]()

### Capture Process

The capture process follows these steps:

1. Configure capture parameters (channels, frequency, trigger, etc.)
2. Validate settings against device capabilities
3. Send capture request to the device
4. Wait for capture to complete
5. Receive captured data from the device
6. Process and format the data for the application
7. Notify the application that capture is complete

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Driver as "LogicAnalyzerDriver"
    participant Hardware as "Logic Analyzer Device"
    
    App->>Driver: StartCapture(session)
    Driver->>Driver: ValidateSettings()
    Driver->>Driver: GetCaptureMode()
    Driver->>Driver: ComposeRequest()
    Driver->>Hardware: Send capture request
    Hardware->>Driver: "CAPTURE_STARTED"
    Driver->>App: Return CaptureError.None
    
    Note over Hardware: Capturing data...
    
    Hardware->>Driver: Send capture length
    Hardware->>Driver: Send captured data
    Hardware->>Driver: Send timestamps (if any)
    
    Driver->>Driver: Process data
    Driver->>App: CaptureCompleted event
```

The driver supports different capture modes depending on the number of channels used:
- Channels_8: Up to 8 channels (1 byte per sample)
- Channels_16: Up to 16 channels (2 bytes per sample)
- Channels_24: Up to 24 channels (4 bytes per sample)

It also supports different trigger types:
- Edge trigger: Triggers on rising or falling edge of a signal
- Complex pattern trigger: Triggers on a specific bit pattern
- Fast pattern trigger: Simplified pattern trigger with less flexibility but higher performance
- Blast capture: Maximum speed capture mode

Sources: [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:273-667](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer.c:205-405]()

### Device Control

The driver provides additional methods for device control:

- **EnterBootloader()**: Puts the device into bootloader mode for firmware updates
- **SendNetworkConfig()**: Configures WiFi settings on network-enabled devices
- **GetVoltageStatus()**: Retrieves power status from battery-operated devices
- **Blink()** and **StopBlink()**: Controls LED blinking for device identification

Sources: [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:672-778]()

## Multi-Device Driver

The `MultiAnalyzerDriver` class extends the functionality to work with multiple connected devices simultaneously, effectively increasing the total available channels.

### Device Setup

The multi-device driver:
1. Connects to multiple physical devices using their respective connection strings
2. Verifies all devices have compatible firmware versions
3. Assigns roles to devices (master and slaves)
4. Presents itself as a single logical device with combined capabilities

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MultiDriver as "MultiAnalyzerDriver"
    participant Device1 as "Logic Analyzer Device 1 (Master)"
    participant Device2 as "Logic Analyzer Device 2 (Slave)"
    
    App->>MultiDriver: MultiAnalyzerDriver(connectionStrings)
    
    MultiDriver->>+Device1: Create LogicAnalyzerDriver
    Device1->>-MultiDriver: Driver instance
    
    MultiDriver->>+Device2: Create LogicAnalyzerDriver
    Device2->>-MultiDriver: Driver instance
    
    MultiDriver->>Device1: Get DeviceVersion
    Device1->>MultiDriver: Version info
    
    MultiDriver->>Device2: Get DeviceVersion
    Device2->>MultiDriver: Version info
    
    Note over MultiDriver: Verify compatible versions
    
    App->>MultiDriver: GetDeviceInfo()
    MultiDriver->>App: Combined device info
```

Sources: [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:75-134]()

### Channel Distribution

When capturing with multiple devices, the multi-driver:
1. Splits the requested channels across physical devices
2. Configures the master device with the actual trigger settings
3. Configures slave devices to use external trigger input
4. Receives and combines data from all devices
5. Presents unified results to the application

```mermaid
flowchart TD
    subgraph "MultiAnalyzerDriver"
        A["StartCapture()"]
        B["SplitChannelsPerDevice()"]
        C["Configure master device"]
        D["Configure slave devices"]
        E["Combine results"]
    end
    
    subgraph "Device1 (Master)"
        F["StartCapture()"]
        G["Capture with trigger"]
    end
    
    subgraph "Device2 (Slave)"
        H["StartCapture()"]
        I["Capture on ext. trigger"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> F
    D --> H
    F --> G
    H --> I
    G --> E
    I --> E
```

The channel distribution is managed by the `SplitChannelsPerDevice` method, which divides the global channel numbers into device-specific channel numbers.

For example, in a two-device setup with 24 channels each:
- Global channels 0-23 → Device 1, channels 0-23
- Global channels 24-47 → Device 2, channels 0-23

Sources: [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:138-324](), [Software/LogicAnalyzer/SharedDriver/MultiAnalyzerDriver.cs:348-366]()

## Emulated Driver

The `EmulatedAnalyzerDriver` provides a way to test the application without physical hardware. It simulates one or more logic analyzer devices with configurable capabilities.

Key features:
- Configurable number of simulated devices
- Reports combined channel count based on simulated setup
- Cannot actually capture data (returns error when capture is attempted)
- Useful for UI testing and development without hardware

Sources: [Software/LogicAnalyzer/SharedDriver/EmulatedAnalyzerDriver.cs:10-99]()

## Device Detection

The `DeviceDetector` class provides platform-specific methods for discovering connected logic analyzer hardware.

### Windows Detection

On Windows, the detector:
1. Searches the Windows Registry for USB serial devices
2. Filters for devices with the specific Vendor ID (1209) and Product ID (3020)
3. Retrieves COM port assignments and serial numbers
4. Returns a list of detected devices with their connection details

### Linux Detection

On Linux, the detector:
1. Examines the `/sys/bus/usb/devices` directory
2. Looks for devices with matching VID/PID
3. Finds the associated TTY device
4. Returns a list of detected devices with their connection details

The detected devices can be used to:
- Create appropriate driver instances
- Configure multi-device setups
- Identify previously connected devices

```mermaid
flowchart TD
    A["DeviceDetector.Detect()"]
    B{Operating System?}
    C["DetectWindows()"]
    D["DetectLinux()"]
    E["Query registry for\nUSB serial devices"]
    F["Find matching VID/PID"]
    G["Search /sys/bus/usb/devices"]
    H["Find matching VID/PID"]
    I["Create DetectedDevice[]"]
    
    A --> B
    B -->|Windows| C
    B -->|Linux| D
    C --> E
    E --> F
    F --> I
    D --> G
    G --> H
    H --> I
```

Sources: [Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs:32-190]()

## Multi-Device Configuration

The application provides a dialog (`MultiComposeDialog`) for configuring multi-device setups. This dialog:
1. Shows all detected devices
2. Allows assigning roles (master/slave) to each device
3. Helps identify physical devices by making their LEDs blink
4. Saves the configuration for automatic device recognition

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Dialog as "MultiComposeDialog"
    participant Detector as "DeviceDetector"
    participant Device as "Hardware Device"
    
    App->>Detector: Detect()
    Detector->>App: DetectedDevice[]
    
    App->>Dialog: Show dialog with devices
    
    loop For each device
        Dialog->>Device: Create LogicAnalyzerDriver
        Dialog->>Device: Blink()
        Dialog->>Dialog: User assigns role
    end
    
    Dialog->>App: Return KnownDevice configuration
    App->>App: Save configuration
```

When a multi-device configuration has been saved, the application can automatically create a `MultiAnalyzerDriver` with the correct device order when those devices are detected again.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs:14-147]()

## Communication Protocol

The driver system communicates with the hardware using a simple binary protocol:

### Protocol Format

Each command frame has:
1. Start condition: `0x55 0xAA`
2. Command byte and optional payload
3. End condition: `0xAA 0x55`

Special bytes in the payload (0x55, 0xAA, 0xF0) are escaped using the escape character 0xF0 and XOR with 0xF0.

### Command Types

| Command | Value | Description |
|---------|-------|-------------|
| ID Request | 0 | Request device identification and capabilities |
| Capture Request | 1 | Configure and start a capture operation |
| WiFi Config | 2 | Configure WiFi settings (if supported) |
| Voltage Status | 3 | Request battery voltage (if supported) |
| Bootloader | 4 | Enter bootloader mode for firmware update |
| Blink On | 5 | Start LED blinking for device identification |
| Blink Off | 6 | Stop LED blinking |

### Response Types

Responses are sent as text strings followed by a newline character, such as:
- `LOGIC_ANALYZER_PICO_V2_4` (device identification)
- `FREQ:200000000` (maximum frequency)
- `CHANNELS:24` (channel count)
- `CAPTURE_STARTED` (capture acknowledgment)
- `CAPTURE_ERROR` (capture failure)

Captured data is sent in binary format with:
1. 4-byte sample count
2. Raw sample data (format depends on capture mode)
3. Optional timestamp data for burst captures

Sources: [Software/LogicAnalyzer/SharedDriver/LogicAnalyzerDriver.cs:96-114](), [Software/LogicAnalyzer/SharedDriver/AnalyzerDriverBase.cs:97-156](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer.c:402-418]()

## Hardware Integration

The driver system integrates with the hardware firmware running on the logic analyzer devices. The firmware:

1. Initializes hardware components (PIO, DMA, GPIO)
2. Processes commands from the driver
3. Configures capture parameters
4. Manages the capture process using PIO state machines
5. Transmits captured data back to the driver

The hardware driver maintains compatibility with different firmware versions through version checking during initialization.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer.c:550-774]()

---

# Page: Command Line Capture Tool

# Command Line Capture Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2025-03-04_175304.zip](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2025-03-04_175304.zip)
- [Electronics/LogicAnalyzer/LogicAnalyzer_JasonYANG170/KiCad 8/AnalyzerBoxPCB_fork-backups/AnalyzerBoxPCB_fork-2025-03-04_175239.zip](Electronics/LogicAnalyzer/LogicAnalyzer_JasonYANG170/KiCad 8/AnalyzerBoxPCB_fork-backups/AnalyzerBoxPCB_fork-2025-03-04_175239.zip)
- [Software/LogicAnalyzer/CLCapture/CLCapture.csproj](Software/LogicAnalyzer/CLCapture/CLCapture.csproj)
- [Software/LogicAnalyzer/CLCapture/Program.cs](Software/LogicAnalyzer/CLCapture/Program.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/SigrokDecoderBridge/PythonInstallation.cs](Software/LogicAnalyzer/LogicAnalyzer/SigrokDecoderBridge/PythonInstallation.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/SigrokDecoderBridge/SigrokPythonEngine.cs](Software/LogicAnalyzer/LogicAnalyzer/SigrokDecoderBridge/SigrokPythonEngine.cs)
- [Software/LogicAnalyzer/SharedDriver/SharedDriver.csproj](Software/LogicAnalyzer/SharedDriver/SharedDriver.csproj)

</details>



The Command Line Capture Tool (CLCapture) provides a non-graphical interface for capturing data from the Logic Analyzer hardware. This tool is designed for automated testing, batch processing, headless server operations, and integration with other tools or scripts. For information about using the graphical user interface for captures, see [Capturing Data](#2.2).

## Overview

CLCapture is a standalone executable that allows users to configure and execute logic analyzer captures through command-line parameters. It supports most of the capture capabilities available in the main application, including:

- Configuration of sampling frequency and capture depth
- Channel selection
- Multiple trigger types (edge, pattern, complex)
- Output in CSV or LAC (Logic Analyzer Capture) format
- Network configuration for WiFi-enabled devices

The tool integrates with the same driver system used by the main application, ensuring consistent behavior across interfaces.

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLCapture["CLCapture.exe"]
        CaptureOpts["Capture Options"]
        NetworkOpts["Network Config Options"]
    end
    
    subgraph "Driver Layer"
        SharedDriver["SharedDriver Library"]
        LADriver["LogicAnalyzerDriver"]
    end
    
    subgraph "Hardware"
        Device["Logic Analyzer Device"]
    end
    
    CLCapture --> CaptureOpts
    CLCapture --> NetworkOpts
    CaptureOpts --> SharedDriver
    NetworkOpts --> SharedDriver
    SharedDriver --> LADriver
    LADriver --> Device
```

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:1-26](), [Software/LogicAnalyzer/CLCapture/CLCapture.csproj:1-25](), [Software/LogicAnalyzer/SharedDriver/SharedDriver.csproj:1-17]()

## Command Line Options

The tool supports two main commands:

1. **Capture** - For capturing logic analyzer data
2. **Network** - For configuring WiFi settings on supported devices

### Capture Command Options

| Option | Description | Required | Format |
|--------|-------------|----------|--------|
| `--address-port` | Serial port name or IP:Port for network connection | Yes | `COM1` or `192.168.1.100:5555` |
| `--output-file` | File to save captured data | Yes | Path with `.csv` or `.lac` extension |
| `--channels` | Channels to capture | Yes | Comma-separated list (e.g., `1,2,3,4`) |
| `--sampling-frequency` | Sampling rate in Hz | Yes | Numeric value |
| `--pre-samples` | Number of samples to capture before trigger | Yes | Numeric value |
| `--post-samples` | Number of samples to capture after trigger | Yes | Numeric value |
| `--burst-count` | Number of consecutive captures | No | Numeric value (default: 1) |
| `--measure-burst` | Measure timing between bursts | No | Flag (no value required) |
| `--trigger` | Trigger configuration | Yes | Format depends on trigger type |

#### Trigger Specification

The trigger can be specified in one of three formats:

1. **Edge Trigger**: `--trigger "e,<channel>,<level>"`
   - `e` - Trigger type identifier
   - `<channel>` - Channel number (1-24)
   - `<level>` - `0` for falling edge, `1` for rising edge

2. **Fast Pattern Trigger**: `--trigger "f,<start_channel>,<pattern>"`
   - `f` - Trigger type identifier
   - `<start_channel>` - First channel in pattern (1-16)
   - `<pattern>` - Binary pattern (up to 5 bits)

3. **Complex Pattern Trigger**: `--trigger "c,<start_channel>,<pattern>"`
   - `c` - Trigger type identifier
   - `<start_channel>` - First channel in pattern (1-16)
   - `<pattern>` - Binary pattern (up to 16 bits)

### Network Configuration Options

| Option | Description | Required |
|--------|-------------|----------|
| `--serial-port` | Serial port connected to device | Yes |
| `--access-point` | WiFi access point name | Yes |
| `--password` | WiFi password | Yes |
| `--address` | IP address to assign to device | Yes |
| `--port` | TCP port for device to listen on | Yes |

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:21-25](), [Software/LogicAnalyzer/CLCapture/Program.cs:311-380]()

## Capture Workflow

The capture process follows a clearly defined workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLCapture.exe"
    participant Driver as "LogicAnalyzerDriver"
    participant Device as "Logic Analyzer Hardware"
    
    User->>CLI: Execute with capture parameters
    CLI->>CLI: Parse and validate arguments
    CLI->>CLI: Create CaptureSession object
    CLI->>Driver: Create driver instance
    Driver->>Device: Connect to device
    Device-->>Driver: Return device capabilities
    CLI->>CLI: Validate parameters against capabilities
    CLI->>Driver: StartCapture(session, callback)
    Driver->>Device: Configure and start acquisition
    Device-->>Driver: Capture completed event
    Driver-->>CLI: CaptureFinished callback
    CLI->>CLI: Write data to output file
    CLI-->>User: Display completion message
```

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:28-238](), [Software/LogicAnalyzer/CLCapture/Program.cs:383-386]()

## Implementation Details

### Capture Session Creation

The tool creates a `CaptureSession` object that contains all necessary parameters for the capture operation:

```mermaid
graph TD
    subgraph "CaptureSession Object"
        Frequency["Frequency\nSampling rate"]
        PreTriggerSamples["PreTriggerSamples\nBuffer before trigger"]
        PostTriggerSamples["PostTriggerSamples\nBuffer after trigger"]
        CaptureChannels["CaptureChannels[]\nChannels to capture"]
        LoopCount["LoopCount\nBurst captures - 1"]
        MeasureBursts["MeasureBursts\nTrack burst timing"]
        TriggerSettings["TriggerType/Channel/Pattern\nTrigger configuration"]
    end
```

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:124-148]()

### Driver Initialization and Capability Checking

The tool connects to the device using the `LogicAnalyzerDriver` class from the SharedDriver library, validating device capabilities against requested parameters:

1. The tool first determines if the connection is via serial port or network
2. It validates that the device supports the requested sampling frequency
3. It checks if the requested pre/post trigger sample counts are within device limits
4. It verifies that the total sample count does not exceed buffer capacity

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:150-195]()

### Capture and Data Handling

The capture process uses an asynchronous pattern:

1. A `TaskCompletionSource` is created to handle the capture completion
2. The capture is started using `driver.StartCapture(session, CaptureFinished)`
3. The application awaits the completion event
4. When the capture completes, the `CaptureFinished` callback sets the task result
5. The main thread continues execution and writes the capture data to the output file

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:197-223](), [Software/LogicAnalyzer/CLCapture/Program.cs:383-386]()

### Output File Generation

The tool supports two output formats:

1. **CSV Format** - A comma-separated values file containing:
   - Header row with channel names
   - One row per sample with 0/1 values for each channel
   - Optional separate file for burst timing information

2. **LAC Format** - A JSON-serialized capture file compatible with the main Logic Analyzer application
   - Contains all capture settings
   - Includes raw sample data
   - Preserves channel information and timing

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:240-309]()

## Network Configuration

For WiFi-enabled logic analyzer devices, the tool provides a network configuration command that allows setting up wireless connectivity:

1. Connect to the device via serial port
2. Verify the device supports WiFi capability
3. Send network configuration including:
   - WiFi access point name
   - Password
   - IP address
   - TCP port
4. The device will restart and connect to the specified network

This functionality allows for transitioning a device from USB/serial connectivity to network operation, enabling remote data acquisition.

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:311-380]()

## Error Handling and Cancellation

The tool implements robust error handling:

- Invalid parameters are detected before attempting connection
- Device capability mismatches are reported with specific error messages
- Hardware errors during capture are propagated to the user
- Cancellation via Ctrl+C is handled gracefully, stopping any in-progress capture

```mermaid
graph TD
    Start["Start Capture"] --> ValidateArgs["Validate Arguments"]
    ValidateArgs -->|"Invalid"| Error1["Report Parameter Error"]
    ValidateArgs -->|"Valid"| Connect["Connect to Device"]
    Connect -->|"Failed"| Error2["Report Connection Error"]
    Connect -->|"Success"| CheckCapabilities["Check Device Capabilities"]
    CheckCapabilities -->|"Incompatible"| Error3["Report Capability Error"]
    CheckCapabilities -->|"Compatible"| StartCapture["Start Capture"]
    StartCapture -->|"Hardware Error"| Error4["Report Hardware Error"]
    StartCapture -->|"Success"| WaitComplete["Wait for Completion"]
    WaitComplete -->|"Cancelled"| Cleanup["Stop Capture & Cleanup"]
    WaitComplete -->|"Completed"| WriteOutput["Write Output Files"]
    
    Error1 --> Exit["Exit with Error"]
    Error2 --> Exit
    Error3 --> Exit
    Error4 --> Exit
    Cleanup --> Exit
    WriteOutput --> ExitSuccess["Exit with Success"]
```

The `Console.CancelKeyPress` event handler ensures that in-progress captures are properly stopped and resources are released when the user presses Ctrl+C.

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:388-400]()

## Usage Examples

### Basic Capture Example

Capture data from channels 1, 2, 3, and 4 at 1 MHz with a rising edge trigger on channel 1:

```
CLCapture.exe capture --address-port COM3 --output-file capture.csv --channels 1,2,3,4 --sampling-frequency 1000000 --pre-samples 1000 --post-samples 10000 --trigger "e,1,1"
```

### Network Capture Example

Capture data from a networked device:

```
CLCapture.exe capture --address-port 192.168.1.100:5555 --output-file capture.lac --channels 1,2,3,4,5,6,7,8 --sampling-frequency 50000000 --pre-samples 500 --post-samples 5000 --trigger "f,1,10101"
```

### Network Configuration Example

Configure a device for WiFi operation:

```
CLCapture.exe network --serial-port COM3 --access-point "MyNetwork" --password "MyPassword" --address 192.168.1.100 --port 5555
```

Sources: [Software/LogicAnalyzer/CLCapture/Program.cs:21-26]()

## Integration with Other Tools

The Command Line Capture Tool is designed to integrate easily with other software:

- **Automation scripts** can invoke the tool with appropriate parameters
- **Test frameworks** can use the tool to capture data during automated tests
- **Data processing pipelines** can automate capture and analysis
- **Remote operation** is possible via SSH or other remote execution mechanisms

The CSV output format facilitates integration with data analysis tools like Excel, MATLAB, Python, or other custom software.

---

# Page: Signal Visualization

# Signal Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Software/LogicAnalyzer/LogicAnalyzer/Classes/AnalyzerColors.cs](Software/LogicAnalyzer/LogicAnalyzer/Classes/AnalyzerColors.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSampleMaker.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSampleMaker.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelViewer.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelViewer.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CreateSamplesDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CreateSamplesDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Extensions/WindowExtensions.cs](Software/LogicAnalyzer/LogicAnalyzer/Extensions/WindowExtensions.cs)

</details>



The Signal Visualization system is responsible for displaying, manipulating, and interacting with the digital waveforms captured by the Logic Analyzer hardware. This page details the components used to render waveforms, annotate signals, measure timings, and interact with captured data.

For information about capturing data, see [Capturing Data](#2.2). For details on protocol analysis applied to these signals, see [Protocol Analysis](#2.6).

## Overview

The Signal Visualization system consists of several specialized components that work together to provide a comprehensive view of captured digital signals:

```mermaid
graph TD
    A["MainWindow"] --> B["SampleViewer"]
    A --> C["ChannelViewer"]
    A --> D["SamplePreviewer"]
    A --> E["SampleMarker"]
    
    B --> F["ISampleDisplay Interface"]
    E --> F
    D --> F
    
    B --> G["IRegionDisplay Interface"] 
    E --> G
    
    B --> H["IMarkerDisplay Interface"]
    
    B --> I["Signal Rendering"]
    I --> J["Interval Computation"]

    C --> K["Channel Management"]
    K --> L["Visibility Control"]
    K --> M["Naming"]
    
    E --> N["Sample Region Operations"]
    N --> O["Cut/Copy/Paste"]
    N --> P["Measure"]
    N --> Q["Region Creation"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:18-21](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelViewer.axaml.cs:14-209](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml.cs:13-14](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:18-19]()

## Core Visualization Components

### SampleViewer

The `SampleViewer` is the central component responsible for rendering digital signal waveforms. It draws each channel's signal transitions and handles various display elements:

- Waveform rendering with high and low states
- Trigger position indicator
- Burst markers
- User-defined markers
- Sample regions for protocol analysis

The component calculates intervals between signal transitions to efficiently render large sample sets and provide timing information.

```mermaid
classDiagram
    class SampleViewer {
        +int PreSamples
        +int[] Bursts
        +AnalyzerChannel[] channels
        +int VisibleSamples
        +int FirstSample
        +int? UserMarker
        +SetChannels()
        +BeginUpdate()
        +EndUpdate()
        +UpdateVisibleSamples()
        +SetUserMarker()
        +AddRegion()
        +RemoveRegion()
        +ClearRegions()
        -ComputeIntervals()
        -Render()
    }
    
    class ISampleDisplay {
        +UpdateVisibleSamples()
    }
    
    class IRegionDisplay {
        +AddRegion()
        +RemoveRegion()
        +ClearRegions()
    }
    
    class IMarkerDisplay {
        +SetUserMarker()
    }
    
    SampleViewer --|> ISampleDisplay
    SampleViewer --|> IRegionDisplay
    SampleViewer --|> IMarkerDisplay
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:20-32](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:176-217]()

### Rendering Logic

The `SampleViewer` uses an efficient rendering approach to display digital signals:

1. **Interval Computation**: Before rendering, the component calculates all transitions between high and low states for each channel, storing them as intervals with start, end, and duration information.

2. **Optimized Drawing**: Instead of rendering every sample point, it only draws lines at signal transitions, significantly improving performance for large datasets.

3. **Visual Indicators**: Special markers are rendered for trigger points, burst boundaries, and user markers.

```mermaid
sequenceDiagram
    participant App as "MainWindow"
    participant Viewer as "SampleViewer"
    participant Cache as "GraphicObjectsCache"
    
    App->>Viewer: "SetChannels(channels, frequency)"
    activate Viewer
    Viewer->>Viewer: "ComputeIntervals(frequency)"
    
    loop For each channel
        Viewer->>Viewer: "Calculate transitions"
        Viewer->>Viewer: "Store intervals"
    end
    
    Viewer->>Viewer: "InvalidateVisual()"
    deactivate Viewer
    
    Note over Viewer: When render needed
    
    Viewer->>Viewer: "Render(context)"
    activate Viewer
    
    Viewer->>Cache: "Get brushes and pens"
    
    loop For each visible sample
        Viewer->>Viewer: "Draw sample lines"
        Viewer->>Viewer: "Draw trigger/burst markers if needed"
    end
    
    Viewer->>Viewer: "Draw channel waveforms"
    deactivate Viewer
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:103-162](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:220-368]()

### ChannelViewer

The `ChannelViewer` component displays channel information and allows users to manage channels:

- Channel names and numbers
- Channel visibility toggling
- Channel renaming
- Channel color indication
- Channel selection for operations

```mermaid
classDiagram
    class ChannelViewer {
        +AnalyzerChannel[] Channels
        +event ChannelEventArgs ChannelClick
        +event EventHandler ChannelVisibilityChanged
        +CreateControls()
        +UpdateChannelVisibility()
    }
    
    class AnalyzerChannel {
        +int ChannelNumber
        +string ChannelName
        +byte[] Samples
        +bool Hidden
        +uint? ChannelColor
        +string TextualChannelNumber
    }
    
    ChannelViewer -- AnalyzerChannel : displays
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelViewer.axaml.cs:14-31](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelViewer.axaml.cs:145-171]()

### SamplePreviewer

The `SamplePreviewer` provides an overview of the entire capture, showing a miniature representation of all channels. It highlights the currently visible portion in the main `SampleViewer`, allowing for quick navigation through large captures.

Key features:
- Zoomed-out view of all captured samples
- Highlight of current view position
- Can be pinned to maintain state
- Implements `ISampleDisplay` interface

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml.cs:13-25](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml.cs:95-125]()

### SampleMarker

The `SampleMarker` component allows users to interact with the displayed signals:

- Select ranges of samples
- Create named regions for analysis
- Cut, copy, paste and delete sample sections
- Measure signal timings
- Add markers at specific points
- Show measurement data

It implements both `ISampleDisplay` and `IRegionDisplay` interfaces for consistency with other components.

```mermaid
classDiagram
    class SampleMarker {
        +int FirstSample
        +int VisibleSamples
        +BurstInfo[] Bursts
        +SampleRegion[] Regions
        +event RegionEventArgs RegionCreated
        +event RegionEventArgs RegionDeleted
        +event SamplesEventArgs SamplesCutted
        +event SamplesEventArgs SamplesCopied
        +event SampleEventArgs SamplesPasted
        +event SampleEventArgs SamplesInserted
        +event SamplesEventArgs SamplesDeleted
        +event SamplesEventArgs MeasureSamples
        +event UserMarkerEventArgs UserMarkerSelected
        +UpdateVisibleSamples()
        +AddRegion()
        +RemoveRegion()
        +ClearRegions()
    }
    
    class ISampleDisplay {
        +UpdateVisibleSamples()
    }
    
    class IRegionDisplay {
        +AddRegion()
        +RemoveRegion()
        +ClearRegions()
    }
    
    SampleMarker --|> ISampleDisplay
    SampleMarker --|> IRegionDisplay
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:18-65](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:176-198]()

## User Interaction Features

### Sample Selection and Manipulation

The Signal Visualization system provides comprehensive tools for interacting with the captured data:

1. **Selection**: Users can select ranges of samples using the `SampleMarker` component
2. **Region Creation**: Selected areas can be saved as named regions for reference or protocol analysis
3. **Copy/Paste Operations**: Selected samples can be cut, copied, and pasted
4. **Deletion/Insertion**: Remove samples or insert new ones at specific positions
5. **User Markers**: Place markers at specific points of interest

```mermaid
flowchart TD
    A["User Selects Samples"] --> B{"Action Type"}
    B -->|"Measure"| C["Display Timing Information"]
    B -->|"Create Region"| D["Named Region Creation"]
    B -->|"Cut/Copy"| E["Sample Buffering"]
    B -->|"Paste"| F["Insert Buffered Samples"]
    B -->|"Delete"| G["Remove Samples"]
    B -->|"Set Marker"| H["Place User Marker"]
    
    D --> I["Region Added to Display"]
    E --> J["Samples Available for Paste"]
    F --> K["Update Channel Data"]
    G --> L["Update Channel Data"]
    H --> M["Update Display with Marker"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:74-164](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:334-551]()

### Context Menu Interface

The `SampleMarker` component provides a context menu for sample operations:

| Menu Item | Function | When Enabled |
|-----------|----------|--------------|
| Cut | Cuts selected samples | When samples are selected |
| Copy | Copies selected samples | When samples are selected |
| Paste | Pastes copied samples | When samples have been copied |
| Insert | Inserts empty space | Always |
| Delete | Removes selected samples | When samples are selected |
| Shift | Shifts samples | Always |
| Measure | Measures selected samples | When samples are selected |
| Create Region | Creates named region | When samples are selected |
| Delete Region | Deletes region | When cursor is over a region |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:74-86](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:490-520]()

## Signal Interval Computation

One of the key optimizations in the visualization system is the pre-computation of signal intervals. This approach:

1. Calculates all transitions between high and low states
2. Stores interval information (start, end, duration, value)
3. Enables efficient rendering of large datasets
4. Provides quick access to timing information

```mermaid
classDiagram
    class interval {
        +bool value
        +int start
        +int end
        +double duration
    }
    
    class SampleViewer {
        -ComputeIntervals()
        -List~interval[]~ intervals
    }
    
    SampleViewer -- interval : creates
```

When the user hovers over a signal, the pre-computed interval data allows the system to immediately display relevant timing information without additional calculations.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:112-162](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:50-100](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:378-384]()

## Sample Generation and Visualization

The system also supports generating synthetic samples for testing or simulation purposes. The `ChannelSampleMaker` component allows users to:

1. Create signal patterns using a Signal Description Language (SDL)
2. Preview the generated signals
3. Adjust sample counts
4. Set specific patterns for each channel

This integrates with the visualization system through the `CreateSamplesDialog`, which manages sample generation for multiple channels simultaneously.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelSampleMaker.axaml.cs:15-127](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/CreateSamplesDialog.axaml.cs:11-120]()

## Integration with Other Subsystems

The Signal Visualization system integrates with several other components of the Logic Analyzer:

1. **Hardware Driver System**: Receives captured sample data through the main application
2. **Protocol Analysis**: Visualizes protocol decoder regions and annotations
3. **Measurement Tools**: Provides sample selection for detailed measurements
4. **Main Application UI**: Embeds within the main window and coordinates with other components

The components implement standardized interfaces (`ISampleDisplay`, `IRegionDisplay`, `IMarkerDisplay`) to ensure consistent behavior and easy integration with the rest of the application.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleViewer.axaml.cs:20-21](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml.cs:18-19]()

## Color Management

Signal colors are managed through the `AnalyzerColors` class, which provides:

1. A palette of unique colors for channels
2. Consistent background colors
3. Methods to retrieve colors for specific channels
4. Special colors for UI elements like user markers

Colors are cached using the `GraphicObjectsCache` for performance, providing pre-created brushes and pens for rendering.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Classes/AnalyzerColors.cs:11-116]()

## Summary

The Signal Visualization system provides comprehensive tools for displaying and interacting with digital waveforms captured by the Logic Analyzer. Through an optimized rendering approach and a set of specialized components, it enables users to analyze, measure, and manipulate complex digital signals efficiently.

---

# Page: Protocol Analysis

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Software/LogicAnalyzer/CLCapture/CLCapture.csproj](Software/LogicAnalyzer/CLCapture/CLCapture.csproj)
- [Software/LogicAnalyzer/LogicAnalyzer/Classes/DecoderCategory.cs](Software/LogicAnalyzer/LogicAnalyzer/Classes/DecoderCategory.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs)
- [Software/LogicAnalyzer/SharedDriver/SharedDriver.csproj](Software/LogicAnalyzer/SharedDriver/SharedDriver.csproj)

</details>



This page documents the protocol analyzer functionality in the Logic Analyzer software, which allows users to decode digital signals into human-readable protocol information. The protocol analysis system integrates with the Sigrok decoder framework to provide support for a wide range of common digital protocols like I²C, SPI, UART, and many others.

For information about signal visualization without protocol decoding, see [Signal Visualization](#2.5).

## Protocol Analysis Architecture

The Logic Analyzer's protocol analysis system consists of several interconnected components that work together to decode captured digital signals and display the results to the user.

```mermaid
graph TD
    subgraph "Protocol Analysis System"
        SigrokManager["SigrokDecoderManager"]
        DecoderOptions["SigrokDecoderOptions"]
        AnnotViewer["AnnotationViewer"]
        SigrokProvider["SigrokProvider"]
    end
    
    subgraph "External Components"
        SigrokDecoders["Python-based Sigrok Decoders"]
        CapturedData["Captured Sample Data"]
        ChannelConfig["Channel Configuration"]
    end
    
    SigrokManager --> |"Manages"| DecoderOptions
    SigrokManager --> |"Provides decoders list"| SigrokProvider
    SigrokManager --> |"Sends decoded data"| AnnotViewer
    
    DecoderOptions --> |"Configures decoders"| SigrokManager
    SigrokProvider --> |"Communicates with"| SigrokDecoders
    
    CapturedData --> SigrokManager
    ChannelConfig --> DecoderOptions
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:1-293](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs:1-559](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:1-380]()

## Protocol Decoder Framework

The Logic Analyzer uses the Sigrok protocol decoder framework, which provides a collection of Python-based protocol decoders. These decoders are organized into categories and can be chained together for multi-layer protocol analysis.

### Decoder Categories

Protocol decoders are organized into categories based on their functionality:

```mermaid
graph TD
    All["All Decoders"]
    Comm["Communication"]
    Storage["Storage"]
    Memory["Memory"]
    Display["Display"]
    DSP["DSP"]
    PC["PC"]
    FPGA["FPGA"]
    MCU["Microcontrollers"]
    Custom["Custom"]
    
    All --- Comm
    All --- Storage
    All --- Memory
    All --- Display
    All --- DSP
    All --- PC
    All --- FPGA
    All --- MCU
    All --- Custom
    
    Comm --- UART["UART/RS-232"]
    Comm --- I2C["I²C"]
    Comm --- SPI["SPI"]
    Comm --- OneWire["1-Wire"]
    
    Storage --- SDIO["SD/MMC"]
    Storage --- SATA["SATA"]
    
    Memory --- DDR["DDR SDRAM"]
    Memory --- EEPROM["EEPROM"]
    
    Display --- HDMI["HDMI"]
    Display --- LCD["LCD"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:82-100](), [Software/LogicAnalyzer/LogicAnalyzer/Classes/DecoderCategory.cs:1-17]()

### Protocol Decoder Manager

The `SigrokDecoderManager` is the central component that:
1. Loads and categorizes available protocol decoders
2. Allows users to add and configure decoders
3. Builds a decoding tree (for multi-layer protocols)
4. Executes the decoding process
5. Delivers the decoded results to the annotation viewer

#### Decoding Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Manager as "SigrokDecoderManager"
    participant Options as "SigrokDecoderOptions"
    participant Provider as "SigrokProvider"
    participant Decoders as "Protocol Decoders"
    participant Viewer as "AnnotationViewer"
    
    User->>Manager: Select protocol decoder
    Manager->>Options: Create decoder options UI
    User->>Options: Configure channel mapping
    User->>Options: Set decoder options
    Options->>Manager: Options updated
    Manager->>Manager: Queue decoding (with 2s delay)
    Manager->>Manager: Generate decoding tree
    Manager->>Provider: Execute decoding with tree
    Provider->>Decoders: Execute Python decoders
    Decoders->>Provider: Return decoded annotations
    Provider->>Manager: Return decoded results
    Manager->>Viewer: Display annotations
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:188-249]()

## Configuring Protocol Decoders

Each protocol decoder is configured through the `SigrokDecoderOptions` control, which allows users to:

1. Map logical channels (e.g., "SCL" and "SDA" for I²C) to physical channels
2. Configure protocol-specific options (e.g., address format, timing parameters)
3. Connect decoders in a chain for multi-layer protocols

### Channel Mapping and Configuration

When a protocol decoder is added, it creates a configuration UI with several sections:

- **Channels**: Mapping between protocol-specific channels and actual captured channels
- **Options**: Protocol-specific configuration options
- **Inputs**: For stacked decoders, selecting the input from another decoder
- **Info**: Additional information about the decoder

```mermaid
graph TD
    subgraph "Decoder Configuration"
        Channels["Channel Mapping"]
        Options["Protocol Options"]
        Inputs["Input Selection"]
    end
    
    Decoder["Protocol Decoder"] --> Channels
    Decoder --> Options
    Decoder --> Inputs
    
    Channels --> |"Maps to"| PhysicalChannels["Physical Channels"]
    Options --> |"Configures"| DecoderBehavior["Decoder Behavior"]
    Inputs --> |"Takes input from"| OtherDecoders["Other Decoders"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs:62-457]()

### Stacked Decoders

The protocol analysis system supports stacked decoders, where the output of one decoder becomes the input to another. This allows for analysis of multi-layer protocols, such as:

1. Decoding UART signals at the physical level
2. Feeding the decoded UART data into a higher-level protocol decoder (e.g., MODBUS)

```mermaid
graph TD
    subgraph "Example: USB Protocol Stack"
        PHY["USB Physical Layer Decoder"]
        PD["USB Packet Decoder"]
        Trans["USB Transaction Decoder"]
        Class["USB Class-specific Decoder"]
    end
    
    PHY --> |"Output becomes input"| PD
    PD --> |"Output becomes input"| Trans
    Trans --> |"Output becomes input"| Class
    
    RawSignals["Raw Digital Signals"] --> PHY
    Class --> |"Human-readable results"| Display["Decoded Results Display"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs:93-150](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:251-287]()

## Visualizing Decoded Protocols

Once protocols are decoded, the results are displayed in the `AnnotationViewer` component, which renders the decoded data in a way that makes it easy to understand the protocol communication.

### Annotation Display

The `AnnotationViewer` displays decoded protocols with:

1. Protocol names on the left
2. Decoded data on the right, aligned with the waveform display
3. Different shapes for different types of protocol elements:
   - Hexagons for longer data segments
   - Round rectangles for medium segments
   - Circles for single-sample events

```mermaid
graph LR
    subgraph "Annotation Viewer"
        ProtocolList["Protocol Names"]
        DecodedData["Decoded Data Display"]
    end
    
    DecodedData --- Segment1["Hexagon: Data Bytes"]
    DecodedData --- Segment2["Round Rectangle: Short Events"]
    DecodedData --- Segment3["Circle: Single-bit Events"]
    
    ProtocolList --> |"Associated with"| DecodedData
    DecodingResult["Decoding Results"] --> |"Rendered as"| DecodedData
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:247-377]()

### Annotation Rendering

Each protocol element (or "segment") is rendered with different shapes and colors based on its type and length:

- **Hexagons**: Used for longer data segments that contain text (e.g., data bytes)
- **Round Rectangles**: Used for medium-length segments
- **Circles**: Used for single-sample events or very short segments
- **Colors**: Each decoder type uses a different color to distinguish between protocols

The viewer also provides tooltips with detailed information when hovering over decoded elements.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:51-103](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:300-377]()

## Decoder Hierarchies and Data Flow

The protocol analysis system supports complex decoder hierarchies, where decoders can be stacked to analyze multi-layer protocols.

### Decoder Tree Structure

```mermaid
graph TD
    subgraph "Decoder Tree Example"
        UART["UART Decoder"]
        MODBUS["MODBUS Decoder"]
        SPI["SPI Decoder"]
        FLASH["SPI Flash Decoder"]
    end
    
    RawData["Raw Sample Data"] --> UART
    RawData --> SPI
    
    UART --> |"uart output"| MODBUS
    SPI --> |"spi output"| FLASH
    
    MODBUS --> DecodedMODBUS["MODBUS Commands & Responses"]
    FLASH --> DecodedFLASH["Flash Memory Operations"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:251-287]()

### Data Flow in Decoding Process

```mermaid
flowchart TD
    Start["Start Decoding"] --> GenerateTree["Generate Decoder Tree"]
    GenerateTree --> FindRoot["Find Root Decoders\n(No Input Required)"]
    FindRoot --> ProcessRoot["Process Root Decoders"]
    ProcessRoot --> |"For each child decoder"| ProcessChild["Process Child Decoders"]
    ProcessChild --> |"More children?"| ProcessChild
    ProcessChild --> |"All processed"| CollectResults["Collect Decoded Results"]
    CollectResults --> DisplayResults["Display in Annotation Viewer"]
    
    subgraph "Root Decoder Processing"
        MapChannels["Map Channels to Decoder Inputs"]
        ApplyOptions["Apply Decoder Options"]
        RunDecoder["Run Decoder Algorithm"]
    end
    
    ProcessRoot --> MapChannels
    MapChannels --> ApplyOptions
    ApplyOptions --> RunDecoder
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:211-249]()

## Implementation Details

### Key Classes

The protocol analysis system consists of several key classes:

| Class | Purpose |
|-------|---------|
| `SigrokDecoderManager` | Main controller for protocol decoders |
| `SigrokDecoderOptions` | UI for configuring individual decoders |
| `AnnotationViewer` | Visualization of decoded protocol data |
| `SigrokProvider` | Bridge to the Sigrok decoder framework |
| `SigrokDecodingTree` | Represents the tree of decoders for execution |
| `SigrokDecodingBranch` | Single branch in the decoder tree |
| `AnnotationsGroup` | Group of related protocol annotations |
| `SigrokAnnotation` | Single protocol annotation type |
| `SigrokAnnotationSegment` | Individual decoded protocol element |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:18-293](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderOptions.axaml.cs:22-559](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:23-380]()

### Performance Considerations

Protocol decoding can be computationally intensive, especially for complex protocols or long captures. The system includes several optimizations:

1. **Delayed decoding**: Changes to decoder configurations trigger a delayed (2-second) decode operation to avoid constant reprocessing while the user is still making changes.
2. **Selective rendering**: Only the annotations visible in the current view are rendered.
3. **Reuse of graphical objects**: The `GraphicObjectsCache` is used to avoid creating new brushes and pens for rendering.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SigrokDecoderManager.axaml.cs:194-209](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/AnnotationViewer.axaml.cs:254-296]()

## Future Enhancements

Potential future enhancements to the protocol analysis system could include:

1. Support for user-created custom decoders
2. Enhanced search and filtering of decoded data
3. Statistical analysis of protocol data (e.g., timing measurements, error rates)
4. Export of decoded data to various formats for further analysis

---

# Page: Measurement Tools

# Measurement Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Software/LogicAnalyzer/LogicAnalyzer/Classes/GraphicObjectsCache.cs](Software/LogicAnalyzer/LogicAnalyzer/Classes/GraphicObjectsCache.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkSettingsDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkSettingsDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Extensions/DoubleExtensions.cs](Software/LogicAnalyzer/LogicAnalyzer/Extensions/DoubleExtensions.cs)

</details>



## Purpose and Scope

The Measurement Tools system provides functionality for analyzing and quantifying signal characteristics within captured data. This subsystem enables users to measure timing relationships, pulse characteristics, and frequency information from selected signal regions. The measurement tools work with data that has already been captured and displayed in the main sample viewer (for signal visualization details, see [Signal Visualization](#2.5)).

## Overview

The Logic Analyzer's measurement tools allow precise timing analysis of digital signals. When a user selects a region of signal data, the system can extract detailed statistics including pulse counts, durations, and frequency measurements. These tools provide both aggregate statistics across the selection and per-channel measurements for detailed analysis.

```mermaid
graph TD
    subgraph "Measurement Flow"
        SV["SampleViewer"] -->|"Region Selection"| SM["SampleMarker"]
        SM -->|"Request Measurement"| MD["MeasureDialog"]
        MD -->|"Per-channel analysis"| CM["ChannelMeasures"]
    end
    
    subgraph "UI Components"
        MD
        CM
    end
    
    subgraph "Data Processing"
        DE["DoubleExtensions"]
    end
    
    CM -->|"Format values"| DE
    MD -->|"Format values"| DE
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml:21-22](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs:25-41](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs:49-119]()

## Key Components

The measurement system consists of several interconnected components that work together to analyze signal data:

```mermaid
classDiagram
    class SampleMarker {
        +Context Menu Options
    }
    
    class MeasureDialog {
        +SetData(string[] ChannelNames, IEnumerable<byte[]> Samples, int SamplingFrequency)
    }
    
    class ChannelMeasures {
        +SetData(string channelName, byte[] channelSamples, int frequency)
        -ProcessPulses()
        -CalculateStatistics()
    }
    
    class DoubleExtensions {
        +ToSmallTime(double Time)
        +ToLargeFrequency(double Frequency)
    }
    
    SampleMarker --> MeasureDialog : Opens
    MeasureDialog --> ChannelMeasures : Creates
    ChannelMeasures --> DoubleExtensions : Uses
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml:19-24](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs:25-41](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs:49-119]()

### SampleMarker

The `SampleMarker` control enables users to select regions of signal data for measurement. It provides a context menu with various operations, including the "Measure" option that launches the measurement dialog.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml:19-24]()

### MeasureDialog

The `MeasureDialog` serves as the main measurement interface, displaying overall statistics about the selected signal region and housing individual `ChannelMeasures` controls for each channel.

Key statistics shown include:
- Total samples in the selection
- Total period (time span of selection)
- Sample period (time between individual samples)

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml:11-19](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs:25-34]()

### ChannelMeasures

The `ChannelMeasures` control provides detailed analysis for a single channel, calculating and displaying:

| Measurement | Description |
|-------------|-------------|
| Total positive pulses | Count of high-state transitions |
| Average positive pulse duration | Mean time spent in high state |
| Predominant positive pulse duration | Most common high-state duration |
| Total negative pulses | Count of low-state transitions |
| Average negative pulse duration | Mean time spent in low state |
| Predominant negative pulse duration | Most common low-state duration |
| Average frequency | Mean signal frequency (based on full cycles) |
| Predominant frequency | Most common signal frequency |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml:9-18](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs:49-119]()

## Measurement Process

The measurement system follows a specific workflow to analyze and display signal statistics:

```mermaid
sequenceDiagram
    participant User
    participant Marker as "SampleMarker"
    participant Dialog as "MeasureDialog"
    participant Channel as "ChannelMeasures"
    
    User->>Marker: Select signal region
    User->>Marker: Right-click and select "Measure"
    Marker->>Dialog: Open measurement dialog
    Dialog->>Dialog: Calculate overall statistics
    
    loop For each channel
        Dialog->>Channel: Create ChannelMeasures control
        Channel->>Channel: Identify positive/negative pulses
        Channel->>Channel: Calculate pulse statistics
        Channel->>Channel: Calculate frequency information
        Channel->>Channel: Format and display results
    end
    
    User->>Dialog: View results
    User->>Dialog: Close dialog
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml.cs:25-41](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs:49-119]()

### Pulse Detection Algorithm

The `ChannelMeasures` control employs a specific algorithm to detect and analyze pulses:

1. Iterate through all samples in the selected region
2. Identify transitions between high (1) and low (0) states
3. Track the duration of each state
4. Categorize durations into positive (high) and negative (low) pulses
5. Calculate statistics on the collected pulse information
6. Filter pulse data to obtain predominant values (using a 95% threshold to eliminate outliers)
7. Calculate frequency information based on complete cycles

The algorithm is implemented in the `SetData` method of `ChannelMeasures`.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml.cs:49-119]()

## Formatting and Display

The measurement system employs special formatting for time and frequency values to ensure readability:

### Time Formatting

Time values are automatically scaled to appropriate units:
- Nanoseconds (ns) for values less than 1μs
- Microseconds (μs) for values from 1μs to 1ms
- Milliseconds (ms) for values from 1ms to 1s
- Seconds (s) for values 1s or greater

This is implemented in the `ToSmallTime` extension method.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Extensions/DoubleExtensions.cs:11-21]()

### Frequency Formatting

Frequency values are similarly scaled:
- Hertz (Hz) for values less than 1kHz
- Kilohertz (kHz) for values from 1kHz to 1MHz
- Megahertz (MHz) for values above 1MHz

This is implemented in the `ToLargeFrequency` extension method.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Extensions/DoubleExtensions.cs:23-31]()

## User Interface

The measurement interface provides a clean, organized view of signal statistics:

```mermaid
graph TD
    subgraph "MeasureDialog"
        Statistics["Global Statistics:
        - Total samples
        - Total period
        - Sample period"]
        
        subgraph "Channel Measurements"
            Channel1["Channel 0"]
            Channel2["Channel 1"]
            Channel3["Channel n..."]
        end
        
        AcceptButton["Accept Button"]
    end
    
    Statistics --- Channel1
    Statistics --- Channel2
    Statistics --- Channel3
    Channel1 --- AcceptButton
    Channel2 --- AcceptButton
    Channel3 --- AcceptButton
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml:11-28](), [Software/LogicAnalyzer/LogicAnalyzer/Controls/ChannelMeasures.axaml:7-29]()

Each `ChannelMeasures` control displays the full set of measurements for a single channel in a two-column layout, with measurement names on the left and values on the right. The measurements are updated in real-time as the selection changes.

## Integration with Main Application

The measurement tools integrate with the main application through the `SampleMarker` context menu. When a user selects a region of interest in the signal display, they can right-click and choose "Measure" to open the measurement dialog.

The Measurement Tools subsystem takes the selected region data (defined by start and end sample indices), extracts the relevant samples for each displayed channel, and performs the measurement calculations. This functionality complements the protocol analysis features (see [Protocol Analysis](#2.6)) by providing quantitative timing information that can be used alongside protocol-specific decoding.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Controls/SampleMarker.axaml:19-24]()

---

# Page: Firmware Architecture

# Firmware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer/.vscode/launch.json](Firmware/LogicAnalyzer/.vscode/launch.json)
- [Firmware/LogicAnalyzer/.vscode/settings.json](Firmware/LogicAnalyzer/.vscode/settings.json)
- [Firmware/LogicAnalyzer/CMakeLists.txt](Firmware/LogicAnalyzer/CMakeLists.txt)
- [Firmware/LogicAnalyzer/LogicAnalyzer.c](Firmware/LogicAnalyzer/LogicAnalyzer.c)
- [Firmware/LogicAnalyzer/LogicAnalyzer.pio](Firmware/LogicAnalyzer/LogicAnalyzer.pio)
- [Firmware/LogicAnalyzer/LogicAnalyzer_Structs.h](Firmware/LogicAnalyzer/LogicAnalyzer_Structs.h)
- [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.c](Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.c)
- [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.h](Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.h)
- [Firmware/LogicAnalyzer_V2/CMakeLists.txt](Firmware/LogicAnalyzer_V2/CMakeLists.txt)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c)
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs](Software/LogicAnalyzer/SharedDriver/CaptureModes.cs)

</details>



## Purpose and Scope

This document describes the architecture of the Logic Analyzer firmware running on the Raspberry Pi Pico and compatible boards. It covers the core components, capture mechanisms, and data flow within the firmware. For information about the software interface that communicates with this firmware, see [Software Architecture](#2).

The Logic Analyzer firmware leverages the Raspberry Pi Pico's Programmable I/O (PIO) and Direct Memory Access (DMA) capabilities to achieve high-speed signal acquisition with precise timing.

## Supported Hardware Platforms

The firmware supports multiple board types, each with specific capabilities and configurations:

| Board Type | Description | Maximum Sample Rate | Buffer Size | WiFi Support |
|------------|-------------|---------------------|-------------|--------------|
| BOARD_PICO | Standard Raspberry Pi Pico | 100MHz (200MHz in Turbo) | 128KB | No |
| BOARD_PICO_2 | Raspberry Pi Pico with expanded memory | 100MHz (200MHz in Turbo) | 384KB | No |
| BOARD_PICO_W | Raspberry Pi Pico W | 100MHz | 128KB | No |
| BOARD_PICO_W_WIFI | Pico W with WiFi enabled | 100MHz | 128KB | Yes |
| BOARD_ZERO | Custom "Zero" board | 100MHz (200MHz in Turbo) | 128KB | No |

The board type and build options are configured in the build settings file, which controls available features and performance parameters.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:1-11](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:1-133](), [Firmware/LogicAnalyzer_V2/CMakeLists.txt:1-137]()

## Architecture Overview

### High-Level Component Diagram

```mermaid
graph TB
    subgraph "Host Interface"
        USB["USB CDC Interface"]
        WiFi["WiFi Interface (Optional)"]
    end

    subgraph "Main Control Logic"
        Main["Main Loop (LogicAnalyzer.c)"]
        Commands["Command Processing"]
    end

    subgraph "Capture Engine"
        Trigger["Trigger Systems"]
        PIO["PIO State Machines"]
        DMA["DMA Controllers"]
        Buffer["Capture Buffer"]
    end

    USB --> Commands
    WiFi --> Commands
    Commands --> Main
    Main --> Trigger
    Trigger --> PIO
    PIO --> DMA
    DMA --> Buffer
    Buffer --> Main
    Main --> USB
    Main --> WiFi

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:1-45](), [Firmware/LogicAnalyzer/LogicAnalyzer.c:1-686]()

### Firmware Data Flow

```mermaid
sequenceDiagram
    participant SW as "Host Software"
    participant FW as "Firmware Main Loop"
    participant TE as "Trigger Engine"
    participant PIO as "PIO State Machines"
    participant DMA as "DMA Channels"
    participant BUF as "Capture Buffer"

    SW->>FW: Send Capture Configuration
    FW->>TE: Configure Trigger System
    FW->>PIO: Load Appropriate PIO Program
    FW->>DMA: Setup DMA Channels
    FW->>SW: CAPTURE_STARTED

    loop Until Trigger
        PIO->>DMA: Transfer Pre-trigger Samples
        DMA->>BUF: Store in Circular Buffer
    end

    TE->>PIO: Trigger Signal
    
    loop Post-trigger Capture
        PIO->>DMA: Transfer Post-trigger Samples
        DMA->>BUF: Store in Buffer
    end

    PIO->>FW: Capture Complete IRQ
    FW->>SW: Transfer Captured Data
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:168-379](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:429-562]()

## Core Components

### Board Configuration System

The firmware uses a hierarchical configuration system:

1. **Build Settings** (`LogicAnalyzer_Build_Settings.cmake`): Controls which board type to compile for and enables/disables features like turbo mode.
2. **Board Settings** (`LogicAnalyzer_Board_Settings.h`): Defines board-specific parameters, pin assignments, and capabilities.
3. **CMake Build System**: Integrates the settings and configures the build process.

This system allows the same codebase to target multiple hardware variants with different capabilities.

```mermaid
graph TD
    BuildSettings["LogicAnalyzer_Build_Settings.cmake"] --> CMakeLists["CMakeLists.txt"]
    BoardSettings["LogicAnalyzer_Board_Settings.h"] --> FirmwareCode["Firmware Code"]
    CMakeLists --> CompileDefinitions["Compile Definitions\nBUILD_PICO, BUILD_PICO_W, etc."]
    CompileDefinitions --> FirmwareCode
    FirmwareCode --> RuntimeDetection["Runtime Feature Detection"]
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:1-11](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:1-133](), [Firmware/LogicAnalyzer_V2/CMakeLists.txt:1-137]()

### PIO State Machines

The Programmable I/O (PIO) subsystem is a key component for high-speed data acquisition. The firmware uses PIO state machines to implement various capture programs:

| PIO Program | Purpose | Description |
|-------------|---------|-------------|
| POSITIVE_CAPTURE | Simple edge trigger (rising) | Captures data on rising edge of trigger signal |
| NEGATIVE_CAPTURE | Simple edge trigger (falling) | Captures data on falling edge of trigger signal |
| COMPLEX_CAPTURE | Complex pattern trigger | Uses separate state machine for pattern matching |
| FAST_CAPTURE | Fast pattern trigger | High-speed pattern matching up to 100MHz |
| BLAST_CAPTURE | Maximum speed capture | Highest sampling rate without pre-trigger buffer |

The PIO programs are defined in `LogicAnalyzer.pio` and loaded at runtime based on the selected capture mode.

```mermaid
graph TB
    subgraph "PIO Programs"
        POSITIVE["POSITIVE_CAPTURE"]
        NEGATIVE["NEGATIVE_CAPTURE"]
        COMPLEX["COMPLEX_CAPTURE"]
        FAST["FAST_CAPTURE"]
        BLAST["BLAST_CAPTURE"]
    end

    subgraph "Trigger Types"
        SimpleEdge["Simple Edge Trigger"]
        ComplexPattern["Complex Pattern Trigger"]
        FastPattern["Fast Pattern Trigger"]
        BlastMode["Blast Capture Mode"]
    end

    SimpleEdge --> POSITIVE
    SimpleEdge --> NEGATIVE
    ComplexPattern --> COMPLEX
    FastPattern --> FAST
    BlastMode --> BLAST

    subgraph "PIO Hardware"
        PIO0["PIO0 Block"]
        PIO1["PIO1 Block"]
        SM0["State Machine 0"]
        SM1["State Machine 1"]
        SM2["State Machine 2"]
        SM3["State Machine 3"]
    end

    PIO0 --- SM0
    PIO0 --- SM1
    PIO1 --- SM2
    PIO1 --- SM3

    POSITIVE -.-> SM0
    NEGATIVE -.-> SM0
    COMPLEX -.-> SM0
    COMPLEX_TRIGGER -.-> SM1
    FAST -.-> SM2
    FAST_TRIGGER -.-> SM3
    BLAST -.-> SM0

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer/LogicAnalyzer.pio:1-426](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:80-166]()

### DMA System

The Direct Memory Access (DMA) system handles data transfer from PIO to the capture buffer without CPU intervention. This is critical for achieving high sampling rates.

The firmware uses different DMA configurations based on the capture mode:

1. **Standard Capture**: Uses ping-pong DMA with two channels chained together to implement a circular buffer for pre-trigger samples.
2. **Blast Capture**: Uses a single DMA channel for maximum speed but without pre-trigger capability.

```mermaid
graph TD
    PIO["PIO FIFO"] --> DMA0["DMA Channel 0"]
    DMA0 --> DMA1["DMA Channel 1"]
    DMA1 --> DMA0
    DMA0 --> Buffer0["Buffer Section 0"]
    DMA1 --> Buffer1["Buffer Section 1"]
    
    Buffer0 --- CaptureBuffer["Circular Capture Buffer"]
    Buffer1 --- CaptureBuffer

    subgraph "DMA Controller"
        DMA0
        DMA1
    end

    subgraph "Memory"
        Buffer0
        Buffer1
        CaptureBuffer
    end

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:429-528]()

## Capture Engine

The capture engine is the central component responsible for data acquisition. It combines PIO state machines, DMA channels, and trigger logic to capture digital signals at high speeds.

### Capture Types

The firmware supports four main capture types:

1. **Simple Capture**: Uses edge detection on a single pin for triggering.
2. **Complex Capture**: Uses pattern matching across multiple pins for triggering.
3. **Fast Capture**: Similar to complex capture but optimized for higher speeds.
4. **Blast Capture**: Maximum speed capture without pre-trigger buffer.

```mermaid
graph TB
    Input["Input Signal Pins"] --> PIO["PIO State Machines"]
    
    subgraph "Capture Types"
        Simple["Simple Edge Capture\nStartCaptureSimple()"]
        Complex["Complex Pattern Capture\nStartCaptureComplex()"]
        Fast["Fast Pattern Capture\nStartCaptureFast()"]
        Blast["Blast Capture\nStartCaptureBlast()"]
    end
    
    PIO --> DMA["DMA Channels"]
    DMA --> Buffer["Capture Buffer\n(circular for pre-trigger)"]
    
    Simple -.-> PIO
    Complex -.-> PIO
    Fast -.-> PIO
    Blast -.-> PIO
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:500-900]()

### Trigger Systems

The firmware implements several trigger systems to initiate capture based on different signal conditions:

#### Simple Edge Trigger

The simple edge trigger detects rising or falling edges on a single pin. It's implemented directly in the PIO program, which continuously samples data while checking the trigger condition.

#### Complex Pattern Trigger

```mermaid
graph TB
    subgraph "Complex Trigger System"
        TriggerSM["Trigger State Machine"]
        CaptureSM["Capture State Machine"]
        TriggerPIN["Interconnect Pin\nCOMPLEX_TRIGGER_OUT_PIN -> COMPLEX_TRIGGER_IN_PIN"]
    end

    Inputs["Input Pins"] --> TriggerSM
    TriggerSM --"Pattern Match"--> TriggerPIN
    TriggerPIN --> CaptureSM
    CaptureSM --> DMAs["DMA System"]
    DMAs --> Buffer["Capture Buffer"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

The complex trigger uses a separate state machine running at maximum speed to continuously monitor input pins for a specific pattern. When the pattern is detected, it signals the capture state machine through an interconnect pin, allowing the main capture program to maintain high efficiency.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:729-898]()

#### Fast Pattern Trigger

The fast pattern trigger is an evolution of the complex trigger, optimized for higher speeds. It creates a 32-instruction jump table where each instruction is a state transition based on input pin values, allowing pattern detection at up to 100MHz.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:566-727]()

#### Blast Capture

Blast capture prioritizes maximum sampling speed (up to 200MHz in turbo mode) by eliminating the pre-trigger buffer and simplifying the trigger mechanism.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:915-1041]()

### Memory Management

The firmware manages capture data in a circular buffer to implement pre-trigger functionality:

```mermaid
graph TB
    subgraph "Capture Buffer Management"
        PreTrigger["Pre-trigger Buffer\n(Circular via DMA)"]
        PostTrigger["Post-trigger Buffer\n(Linear)"]
        Buffer["Complete Capture Buffer"]
    end

    PreTrigger --> Buffer
    PostTrigger --> Buffer
    
    Trigger["Trigger Event"] -- "Sets Position" --> PreTrigger
    Trigger -- "Initiates" --> PostTrigger
    
    Buffer --> USBTransfer["USB Transfer to Host"]

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:170-225]()

## Communication Protocol

The firmware communicates with the host software using a simple protocol:

```mermaid
sequenceDiagram
    participant Host as "Host Software"
    participant Firmware as "Firmware"
    
    Host->>Firmware: ID Request (0x55, 0xAA, 0x00, ..., 0xAA, 0x55)
    Firmware->>Host: "LOGIC_ANALYZER_BOARD_VERSION\n"
    
    Host->>Firmware: Capture Request with Parameters
    Firmware->>Host: "CAPTURE_STARTED\n"
    
    Note over Firmware: Capture Process Running
    
    Firmware->>Host: Binary Length (4 bytes)
    Firmware->>Host: Binary Capture Data
    Firmware->>Host: Timestamp Count (1 byte)
    Firmware->>Host: Timestamp Data (if any)
```

Each binary message begins with `0x55, 0xAA` and ends with `0xAA, 0x55`. The protocol includes an escape mechanism using `0xF0` to handle cases where these sequences appear in the data.

Sources: [Firmware/LogicAnalyzer/LogicAnalyzer.c:140-353]()

### WiFi Functionality

For boards that support WiFi (BOARD_PICO_W_WIFI), the firmware includes a TCP server that mirrors the USB communication protocol, allowing remote control and data transfer.

```mermaid
graph TB
    subgraph "WiFi Core (Core 1)"
        TCP["TCP Server"]
        WiFiState["WiFi State Machine"]
        EventHandler["Event Handler"]
    end
    
    subgraph "Main Core (Core 0)"
        MainLoop["Main Loop"]
        CommandProc["Command Processing"]
        CaptureEngine["Capture Engine"]
    end
    
    TCP <--> MainCore["Inter-Core Communication\n(Event Queues)"]
    WiFiState <--> MainCore
    EventHandler <--> MainCore
    
    MainCore --> CommandProc
    CommandProc --> CaptureEngine
    CaptureEngine --> CommandProc
    
    RemoteClient["Remote Client"] <--> TCP

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.c:1-307](), [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.h:1-24]()

## Build and Configuration System

The firmware build system uses CMake to manage board variants and feature configurations:

```mermaid
graph TB
    Settings["LogicAnalyzer_Build_Settings.cmake"] --> CMake["CMakeLists.txt"]
    BoardDefs["LogicAnalyzer_Board_Settings.h"] --> Source["Source Files"]
    CMake --> CompileDefs["Compile Definitions"]
    CompileDefs --> Source
    Source --> Binary["Firmware Binary"]
    
    subgraph "Board Types"
        PICO["BOARD_PICO"]
        PICO2["BOARD_PICO_2"]
        PICOW["BOARD_PICO_W"]
        PICOWIFI["BOARD_PICO_W_WIFI"]
        ZERO["BOARD_ZERO"]
    end
    
    Settings --> PICO
    Settings --> PICO2
    Settings --> PICOW
    Settings --> PICOWIFI
    Settings --> ZERO
    
    TurboMode["TURBO_MODE Setting"] --> CMake

    classDef default fill:white,stroke:#333,stroke-width:1px;
```

The build settings are configured through `LogicAnalyzer_Build_Settings.cmake`, which selects the board type and optional features like turbo mode.

Sources: [Firmware/LogicAnalyzer_V2/CMakeLists.txt:1-137](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:1-11]()

## Firmware Execution Flow

```mermaid
graph TB
    Init["Initialize\n- USB/WiFi\n- Board Hardware"] --> MainLoop["Main Loop"]
    MainLoop --> CheckCapturing{"Capturing?"}
    
    CheckCapturing -- "Yes" --> CheckPIOStatus{"PIO Still Running?"}
    CheckPIOStatus -- "Yes" --> LEDToggle["Toggle LED"] --> CheckCancel{"Check for Cancel"}
    CheckCancel -- "Cancel Received" --> StopCapture["StopCapture()"] --> CaptureFinished
    CheckCancel -- "No Cancel" --> MainLoop
    
    CheckPIOStatus -- "No" --> GetData["Get Captured Data"] --> SendData["Send Data to Host"] --> CaptureFinished["Set capturing = false"]
    CaptureFinished --> MainLoop
    
    CheckCapturing -- "No" --> ProcessInput["Process Input from Host"] --> CommandDetected{"Command Detected?"}
    CommandDetected -- "No" --> MainLoop
    CommandDetected -- "Yes" --> ProcessCommand["Process Command"]
    
    ProcessCommand -- "ID Request" --> SendID["Send ID String"] --> MainLoop
    ProcessCommand -- "Capture Request" --> ConfigCapture["Configure Capture Engine"] --> StartCapture["Start Capture\nset capturing = true"] --> MainLoop
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [Firmware/LogicAnalyzer/LogicAnalyzer.c:500-686]()

## Conclusion

The Logic Analyzer firmware architecture is designed to leverage the Raspberry Pi Pico's PIO and DMA capabilities to achieve high-speed signal capture. By using multiple capture types and trigger mechanisms, it offers flexibility for different signal analysis needs, from simple edge-triggered capture to complex pattern matching.

The modular design allows for different board configurations while maintaining a consistent capture engine architecture and communication protocol. This enables the same codebase to target various hardware variants with different capabilities, from basic Pico boards to WiFi-enabled variants with remote access.

---

# Page: Capture Engine

# Capture Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer_V2/CMakeLists.txt](Firmware/LogicAnalyzer_V2/CMakeLists.txt)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio](Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c)
- [Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip](Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip)
- [Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip](Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip)
- [Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf](Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf)
- [Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h](Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h)
- [Firmware/PiMoroni Plus 2 files/rp2_psram.c](Firmware/PiMoroni Plus 2 files/rp2_psram.c)
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs](Software/LogicAnalyzer/SharedDriver/CaptureModes.cs)

</details>



The Capture Engine is the core component of the Logic Analyzer firmware that enables high-speed data acquisition from digital signals. It leverages the Raspberry Pi Pico's Programmable I/O (PIO) state machines and Direct Memory Access (DMA) controllers to achieve sampling rates up to 100MHz in standard mode and 200MHz in turbo mode. This page explains how the capture engine works, its architecture, and the different capture modes available.

## Architecture Overview

The Capture Engine architecture consists of several tightly integrated components:

```mermaid
graph TD
    subgraph "Inputs"
        InputPins["Input Signal Pins"]
        TriggerPin["Trigger Pin/Pattern"]
    end
    
    subgraph "Processing"
        PIOPrograms["PIO Programs"]
        StateMachines["State Machines"]
        DMAChannels["DMA Channels"]
    end
    
    subgraph "Storage"
        CaptureBuffer["Capture Buffer (128KB-384KB)"]
    end
    
    InputPins --> StateMachines
    TriggerPin --> StateMachines
    PIOPrograms --> StateMachines
    StateMachines --> |"FIFO"| DMAChannels
    DMAChannels --> CaptureBuffer
    
    subgraph "Control Functions"
        StartCapture["StartCapture* Functions"]
        CompletionHandlers["Capture Completion Handlers"]
    end
    
    StartCapture --> |"Configure"| StateMachines
    StartCapture --> |"Setup"| DMAChannels
    StateMachines --> |"Interrupt"| CompletionHandlers
    DMAChannels --> |"Interrupt"| CompletionHandlers
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:15-45]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:37-57]()

## Capture Modes

The Logic Analyzer supports four different capture modes, each with unique capabilities:

| Capture Mode | Function | Max Sampling Rate | Trigger Type | Pre-trigger | Description |
|--------------|----------|-------------------|--------------|-------------|-------------|
| Simple | `StartCaptureSimple` | 100/200MHz | Edge | Yes | Basic edge-triggered capture |
| Complex | `StartCaptureComplex` | 100MHz | Pattern (16-bit) | Yes | Pattern matching with some latency |
| Fast | `StartCaptureFast` | 100MHz | Pattern (5-bit) | Yes | Low-latency pattern matching |
| Blast | `StartCaptureBlast` | 200/400MHz | Manual | No | Maximum speed capture |

Additionally, the Capture Engine supports three channel modes that affect how data is stored:

| Channel Mode | Enum Value | Data Size | Buffer Capacity |
|--------------|------------|-----------|----------------|
| 8-Channel | `MODE_8_CHANNEL` | 8-bit | Full buffer |
| 16-Channel | `MODE_16_CHANNEL` | 16-bit | 1/2 buffer |
| 24-Channel | `MODE_24_CHANNEL` | 32-bit | 1/4 buffer |

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h:9-15]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:75-78]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:52-58]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:72-78]()

## PIO Programs

The Capture Engine uses different PIO programs depending on the capture mode. These programs are written in PIO assembly language and loaded into the PIO instruction memory:

```mermaid
graph TD
    subgraph "PIO Programs"
        BLAST["BLAST_CAPTURE<br>Maximum Speed"]
        POSITIVE["POSITIVE_CAPTURE<br>Rising Edge Trigger"]
        NEGATIVE["NEGATIVE_CAPTURE<br>Falling Edge Trigger"]
        COMPLEX["COMPLEX_CAPTURE<br>Pattern Trigger"]
        FAST["FAST_CAPTURE<br>Fast Pattern Trigger"]
    end
    
    Program["pio_add_program()"] --> BLAST
    Program --> POSITIVE
    Program --> NEGATIVE
    Program --> COMPLEX
    Program --> FAST
    
    Blast["StartCaptureBlast()"] --> |"Uses"| BLAST
    Simple1["StartCaptureSimple()<br>(trigger=rising)"] --> |"Uses"| POSITIVE
    Simple2["StartCaptureSimple()<br>(trigger=falling)"] --> |"Uses"| NEGATIVE
    Complex["StartCaptureComplex()"] --> |"Uses"| COMPLEX
    FastCapture["StartCaptureFast()"] --> |"Uses"| FAST
    
    BLAST --> |"Single stage<br>capture"| FIFO["PIO FIFO"]
    POSITIVE --> |"Two stage<br>pre/post capture"| FIFO
    NEGATIVE --> |"Two stage<br>pre/post capture"| FIFO
    COMPLEX --> |"Two stage<br>with separate<br>trigger SM"| FIFO
    FAST --> |"Two stage<br>with separate<br>trigger SM"| FIFO
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio:1-216]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:655-656]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:419-421]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:822-823]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:975-981]()

## DMA Configuration

To achieve high-speed, zero-CPU-overhead data transfer, the Capture Engine configures DMA channels in a ping-pong configuration:

```mermaid
graph TD
    PIO["PIO RX FIFO"] --> |"Data Source"| DMA1["DMA Channel 1<br>(dmaPingPong0)"]
    DMA1 --> |"Write"| Buffer1["First Half<br>of Capture Buffer"]
    DMA1 --> |"Chain to"| DMA2["DMA Channel 2<br>(dmaPingPong1)"]
    
    PIO --> |"Data Source"| DMA2
    DMA2 --> |"Write"| Buffer2["Second Half<br>of Capture Buffer"]
    DMA2 --> |"Chain to"| DMA1
    
    IRQ["DMA IRQ Handler<br>(dma_handler)"] --> |"Reset Addresses"| DMA1
    IRQ --> |"Reset Addresses"| DMA2
    
    subgraph "DMA Configuration"
        ConfigDMA["configureCaptureDMAs()"]
        ConfigDMA --> |"Configure"| DMA1
        ConfigDMA --> |"Configure"| DMA2
    end
    
    subgraph "Blast Mode"
        ConfigBlast["configureBlastDMA()"]
        ConfigBlast --> |"Configure Single DMA"| DMA1
    end
```

The key aspects of the DMA configuration are:
- For normal capture modes, two chained DMA channels form a circular buffer
- Each DMA transfer is triggered by the PIO FIFO (DREQ)
- When a DMA channel completes, it triggers an IRQ that resets its write address
- In Blast mode, a single DMA channel is used for maximum performance

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:25-28]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:429-469]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:472-528]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:230-250]()

## Trigger Mechanisms

The Logic Analyzer implements several sophisticated trigger mechanisms:

### Simple Edge Trigger

Uses the PIO `JMP PIN` instruction to detect edge transitions on a single input pin:

```mermaid
sequenceDiagram
    participant Input as Input Pin
    participant PIO as PIO State Machine
    participant Buffer as Capture Buffer
    
    Note over PIO: Pre-trigger phase
    loop Until trigger
        Input->>PIO: Sample signals
        PIO->>Buffer: Store in circular buffer
        PIO->>PIO: JMP PIN instruction checks for edge
    end
    
    Note over PIO: Trigger detected
    
    Note over PIO: Post-trigger phase
    loop Until post-trigger count reached
        Input->>PIO: Sample signals
        PIO->>Buffer: Store post-trigger samples
    end
    
    PIO->>CPU: Send IRQ 0 to notify completion
```

### Complex and Fast Pattern Triggers

Uses a separate state machine to detect multi-bit patterns:

```mermaid
graph TD
    subgraph "Complex Pattern Trigger"
        InputPins1["Input Pins"] --> TriggerSM["Trigger State Machine<br>(sm_Trigger)"]
        TriggerSM --> |"Compares to<br>trigger value"| Compare["Pattern Matching"]
        Compare --> |"When matched"| TriggerOut["COMPLEX_TRIGGER_OUT_PIN<br>(GPIO 0)"]
        TriggerOut --> TriggerIn["COMPLEX_TRIGGER_IN_PIN<br>(GPIO 1)"]
        TriggerIn --> |"JMP PIN"| CaptureSM["Capture State Machine<br>(sm_Capture)"]
    end
    
    subgraph "Fast Pattern Trigger"
        InputPins2["Input Pins"] --> |"MOV PC, PINS<br>Instruction"| JumpTable["PIO Jump Table<br>(32 instructions)"]
        JumpTable --> |"When pattern<br>matched"| TriggerOut2["COMPLEX_TRIGGER_OUT_PIN<br>(GPIO 0)"]
        TriggerOut2 --> TriggerIn2["COMPLEX_TRIGGER_IN_PIN<br>(GPIO 1)"]
        TriggerIn2 --> |"JMP PIN"| CaptureSM2["Capture State Machine<br>(sm_Capture)"]
    end
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:732-753]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:566-577]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:141-164]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:83-113]()

## Capture Buffer Management

The capture buffer is a statically allocated array that holds the captured samples:

```mermaid
graph LR
    subgraph "Capture Buffer"
        Pre["Pre-trigger Samples<br>(Circular Buffer)"]
        Trigger["Trigger Point"]
        Post["Post-trigger Samples<br>(Linear Buffer)"]
    end
    
    Pre --> Trigger
    Trigger --> Post
    
    subgraph "Buffer Size by Board"
        PICO["BOARD_PICO<br>128KB"]
        PICO2["BOARD_PICO_2<br>384KB (PSRAM)"]
        PICOW["BOARD_PICO_W<br>128KB"]
    end
    
    subgraph "Access Functions"
        GetBuffer["GetBuffer()"]
        FindTail["find_capture_tail()"]
    end
    
    GetBuffer --> |"Returns"| Pre
    GetBuffer --> |"Returns"| Trigger
    GetBuffer --> |"Returns"| Post
    FindTail --> |"Finds last<br>captured sample"| Post
```

The capture buffer's size depends on the board type, with the Pico 2 having the largest buffer (384KB) due to its PSRAM capabilities. The buffer is managed as a circular buffer during pre-trigger capture and a linear buffer during post-trigger capture.

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:73]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:59]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:79]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:170-212]()

## Initialization and Capture Flow

The complete flow of a capture operation:

```mermaid
sequenceDiagram
    participant Host as Host Computer
    participant Driver as Driver Interface
    participant Start as StartCapture Functions
    participant PIO as PIO State Machines
    participant DMA as DMA Channels
    participant Buffer as Capture Buffer
    participant Complete as Completion Handlers
    
    Host->>Driver: Configure capture parameters
    Driver->>Start: Call appropriate StartCapture function
    
    Start->>Buffer: Clear buffer
    Start->>PIO: Load appropriate PIO program
    Start->>PIO: Configure state machine(s)
    Start->>DMA: Setup DMA channels
    
    Note over PIO, DMA: Pre-trigger phase
    loop Until trigger
        PIO->>DMA: Transfer samples
        DMA->>Buffer: Store in circular buffer
    end
    
    Note over PIO: Trigger condition met
    
    Note over PIO, DMA: Post-trigger phase
    loop Until complete
        PIO->>DMA: Transfer samples
        DMA->>Buffer: Store samples linearly
    end
    
    PIO->>Complete: Send interrupt
    Complete->>PIO: Stop state machines
    Complete->>DMA: Abort DMA transfers
    Complete->>Driver: Set captureFinished flag
    
    Driver->>Host: Return captured data
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:566-897]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:276-425]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:529-562]()

## Specialized Capture Types

### Blast Capture

The Blast Capture mode is optimized for maximum speed (up to 400MHz in turbo mode) by simplifying the capture process:

```mermaid
graph TD
    Start["StartCaptureBlast()"] --> |"Configure"| PIO["PIO (BLAST_CAPTURE program)"]
    Start --> |"Setup"| DMA["Single DMA Channel"]
    
    PIO --> |"Wait for<br>trigger pin"| Trigger["JMP PIN Loop"]
    Trigger --> |"When triggered"| Capture["Continuous Capture"]
    Capture --> |"FIFO"| DMA
    DMA --> Buffer["Capture Buffer"]
    DMA --> |"On completion"| IRQ["blast_capture_completed()"]
    
    subgraph "Blast Features"
        MaxSpeed["Maximum Sample Rate<br>(200/400MHz)"]
        NoPre["No Pre-trigger<br>Buffer"]
        HighPriority["DMA High Priority"]
    end
```

### Complex and Fast Trigger Operation

```mermaid
sequenceDiagram
    participant Input as Input Pins
    participant TrigSM as Trigger State Machine
    participant CapSM as Capture State Machine
    participant DMA as DMA Channels
    participant Buffer as Capture Buffer
    
    Note over CapSM, Buffer: Pre-trigger phase (circular buffer)
    
    loop Until pattern detected
        Input->>TrigSM: Sample trigger pins
        TrigSM->>TrigSM: Compare to pattern
        Input->>CapSM: Sample all pins
        CapSM->>DMA: Transfer samples
        DMA->>Buffer: Store in buffer
    end
    
    TrigSM->>CapSM: Set trigger pin high
    
    Note over CapSM, Buffer: Post-trigger phase (linear buffer)
    
    loop Until post-count reached
        Input->>CapSM: Sample all pins
        CapSM->>DMA: Transfer samples
        DMA->>Buffer: Store in buffer
    end
    
    CapSM->>CPU: Send IRQ for completion
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:915-1005]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:566-727]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:729-897]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio:1-216]()

## Board-Specific Optimizations

Different board versions have specific optimizations:

| Board | Buffer Size | Max Frequency | Special Features |
|-------|-------------|---------------|-----------------|
| PICO | 128KB | 100/200MHz | Supports complex trigger |
| PICO_2 | 384KB | 100/200MHz | Larger buffer with PSRAM |
| PICO_W | 128KB | 100MHz | WiFi connectivity |
| PICO_W_WIFI | 128KB | 100MHz | Active WiFi functionality |
| ZERO | 128KB | 100/200MHz | Different pin mapping |

The Capture Engine adapts to the available hardware resources and board capabilities through the board settings defined in `LogicAnalyzer_Board_Settings.h`.

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:42-131]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:1-11]()
- [Firmware/LogicAnalyzer_V2/CMakeLists.txt:92-114]()

## Performance Considerations

The Capture Engine is designed to maximize performance through several techniques:

1. **Zero-CPU Transfer**: Using DMA channels to transfer data without CPU intervention
2. **Programmable I/O**: Utilizing PIO state machines for precise timing and high-speed sampling
3. **Ping-Pong DMA**: Implementing a continuous capture system with dual DMA channels
4. **Turbo Mode**: Optional overclock to 200MHz for higher sampling rates
5. **RAM-only Operation**: Setting binary type to copy_to_ram for improved timing precision

The careful design of the PIO programs and DMA configuration allows the Logic Analyzer to achieve impressive sampling rates while maintaining flexibility in trigger options.

Sources:
- [Firmware/LogicAnalyzer_V2/CMakeLists.txt:74-77]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:5-7]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:462-468]()

---

# Page: Trigger Systems

# Trigger Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer_V2/CMakeLists.txt](Firmware/LogicAnalyzer_V2/CMakeLists.txt)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio](Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c)
- [Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip](Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip)
- [Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip](Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip)
- [Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf](Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf)
- [Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h](Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h)
- [Firmware/PiMoroni Plus 2 files/rp2_psram.c](Firmware/PiMoroni Plus 2 files/rp2_psram.c)
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs](Software/LogicAnalyzer/SharedDriver/CaptureModes.cs)

</details>



This document provides a detailed explanation of the various trigger systems implemented in the Logic Analyzer firmware. These trigger systems determine when and how the Logic Analyzer begins capturing data, offering different trade-offs between triggering flexibility, capture speed, and timing precision.

For information about the overall capture process in the software, see [Capturing Data](#2.2). For details on the hardware implementation of the capture engine that works with these trigger systems, see [Capture Engine](#3.1).

## Trigger Types Overview

The Logic Analyzer firmware implements four distinct trigger systems:

```mermaid
flowchart TD
    subgraph "Trigger Systems"
        SimpleEdge["Simple Edge Trigger"]
        ComplexPattern["Complex Pattern Trigger"]
        FastPattern["Fast Pattern Trigger"]
        BlastCapture["Blast Capture Mode"]
    end

    SimpleEdge -->|"Basic capability"| Features1["- Single pin edge detection
                    - Rising or falling edge
                    - Up to 100/200 MHz
                    - Supports loop counting"]
                    
    ComplexPattern -->|"Advanced capability"| Features2["- Up to 16-bit pattern matching
                        - Max 66 MHz trigger detection
                        - Can capture at up to 100/200 MHz"]
                        
    FastPattern -->|"Optimized capability"| Features3["- Up to 5-bit pattern matching
                      - Max 100/200 MHz trigger detection
                      - Lower latency than Complex
                      - More timing precision"]
                      
    BlastCapture -->|"Maximum speed"| Features4["- Simple trigger pin
                      - Maximum sampling rate
                      - Up to 200/400 MHz
                      - No pre-trigger samples"]
```

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:74-78]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:53-58]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:73-78]()

## Simple Edge Trigger

The Simple Edge Trigger is the most basic triggering mechanism that detects either a rising edge (low-to-high transition) or a falling edge (high-to-low transition) on a single input pin. 

### Operation

The trigger system continuously samples the input signal and waits for the specified edge condition on the designated trigger pin. Once the condition is met, it begins capturing the specified number of post-trigger samples. This trigger mode also supports capturing multiple trigger events (burst captures) with timestamps.

```mermaid
sequenceDiagram
    participant Pin as "Trigger Pin"
    participant PIO as "PIO State Machine"
    participant Buffer as "Capture Buffer"
    
    Note over Pin,Buffer: Simple Edge Trigger (Rising Edge)
    
    Pin->>PIO: Signal level (continuously)
    
    loop Pre-trigger
        PIO->>Buffer: Store samples in circular buffer
    end
    
    Pin->>PIO: Rising edge detected
    
    Note over PIO: Transition to post-trigger capture
    
    loop Post-trigger
        Pin->>PIO: Signal level (continuously)
        PIO->>Buffer: Store post-trigger samples
    end
    
    PIO->>PIO: Generate IRQ 0 to signal completion
```

### Implementation Details

The Simple Edge Trigger utilizes one of two PIO programs depending on the edge direction:
- `POSITIVE_CAPTURE` program for rising edge detection
- `NEGATIVE_CAPTURE` program for falling edge detection

These programs are implemented in assembly language with a wrap region that continuously captures data until the trigger condition is met. Upon triggering, the programs jump to a post-capture region that captures the specified number of post-trigger samples.

The firmware can optionally measure time between multiple trigger events (bursts) using interrupts and the SysTick timer.

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio:15-87]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:381-425]()

## Complex Pattern Trigger

The Complex Pattern Trigger provides more advanced triggering capabilities by detecting specific bit patterns across multiple input pins.

### Operation

This trigger mechanism uses two coordinated PIO state machines:
1. A trigger state machine that continuously monitors a set of pins for a specific pattern
2. A capture state machine that collects data both before and after the trigger condition

When the trigger pattern is detected, the trigger state machine sets a dedicated interconnect pin high, which the capture state machine uses as its "jump pin" to transition from pre-trigger to post-trigger capture.

```mermaid
graph TD
    subgraph "Complex Trigger Implementation"
        Pins["Input Pins"]
        TPIO["Trigger PIO State Machine"]
        CPIO["Capture PIO State Machine"]
        InterconnectPin["Interconnect Pin<br>(COMPLEX_TRIGGER_OUT_PIN to COMPLEX_TRIGGER_IN_PIN)"]
        Buffer["Capture Buffer"]
        
        Pins --> TPIO
        Pins --> CPIO
        TPIO -->|"Sets high when<br>pattern matched"| InterconnectPin
        InterconnectPin -->|"Signals trigger<br>condition met"| CPIO
        CPIO -->|"Stores samples"| Buffer
    end
```

### Technical Considerations

The Complex Pattern Trigger has some important characteristics and limitations:
- The trigger detection operates at a maximum of 66 MHz
- The data capture can run at up to 100/200 MHz (depending on board)
- There is a small delay between pattern detection and trigger (approximately 25ns)
- For slower capture speeds, the trigger might be missed if the pattern appears for less time than a capture cycle

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:729-753]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:83-113]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:314-344]()
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs:10-13]()

## Fast Pattern Trigger

The Fast Pattern Trigger is an evolution of the Complex Pattern Trigger, designed to overcome some of its limitations by offering higher speed pattern matching and lower latency.

### Operation

Like the Complex Trigger, the Fast Pattern Trigger uses two PIO state machines:
1. A dedicated trigger state machine optimized for speed
2. A capture state machine that handles data acquisition

The key innovation is the use of a cleverly designed 32-instruction jump table in the trigger PIO. Each instruction is either a conditional move of pin values to program counter or a self-loop that activates the trigger signal.

```mermaid
graph TD
    subgraph "Fast Pattern Trigger Implementation"
        Pins["Input Pins"]
        TriggerPIO["Trigger PIO (PIO0)<br>Jump Table Program"]
        CapturePIO["Capture PIO (PIO1)<br>Capture Program"]
        InterconnectPin["Interconnect Pin<br>(COMPLEX_TRIGGER_OUT_PIN to COMPLEX_TRIGGER_IN_PIN)"]
        Buffer["Capture Buffer"]
        
        Pins --> TriggerPIO
        Pins --> CapturePIO
        TriggerPIO -->|"Sets high when<br>pattern matched"| InterconnectPin
        InterconnectPin -->|"Signals trigger<br>condition met"| CapturePIO
        CapturePIO -->|"Stores samples<br>via DMA"| Buffer
        
        subgraph "Jump Table Structure"
            Instr0["0: MOV PC, PINS SIDE 0"]
            Instr1["1: MOV PC, PINS SIDE 0"]
            InstrP["Pattern Address: JMP pattern SIDE 1"]
            Instr31["31: MOV PC, PINS SIDE 0"]
            
            Instr0 --- Instr1
            Instr1 --- InstrP
            InstrP --- Instr31
        end
    end
```

### Technical Improvements

The Fast Pattern Trigger brings significant improvements compared to the Complex Pattern Trigger:
- Increased pattern detection speed of up to 100/200 MHz (board dependent)
- Reduced maximum latency from trigger to capture (approximately 3 cycles)
- Uses separate PIO units to avoid contention
- Limited to patterns of up to 5 bits

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:566-586]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:120-167]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:274-305]()
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs:10-13]()

## Blast Capture Mode

The Blast Capture Mode is designed for maximum sampling speed at the expense of triggering sophistication.

### Operation

In Blast Capture Mode, the firmware sets up a simplified capture system:
- Uses a single trigger pin with optional inversion
- No pre-trigger buffer (only captures post-trigger)
- Maximizes sampling rate by using optimized PIO program
- Configures DMA for maximum throughput with high bus priority

```mermaid
sequenceDiagram
    participant Pin as "Trigger Pin"
    participant PIO as "PIO Blast Capture SM"
    participant DMA as "High-Priority DMA"
    participant Buffer as "Capture Buffer"
    
    Note over Pin,Buffer: Blast Capture Mode
    
    Pin->>PIO: Signal level (continuously)
    
    loop Wait for trigger
        PIO-->>PIO: jmp pin LOOP (wait for trigger)
    end
    
    Pin->>PIO: Trigger condition met
    
    loop Post-trigger capture (maximum speed)
        PIO->>DMA: Transfer captured data
        DMA->>Buffer: Write at maximum speed
    end
    
    DMA->>DMA: Signal completion via IRQ
```

### Technical Details

The Blast Capture Mode can achieve sampling rates of up to 200 MHz on standard boards and up to 400 MHz when TURBO_MODE is enabled. This exceptional speed is achieved through:
- A minimal PIO program with just two instructions
- Maximum DMA bus priority
- No pre-trigger sample management overhead
- Simplified trigger condition

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio:1-13]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:429-469]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:915-1016]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:349-379]()

## Trigger System Configuration and Integration

The trigger systems are integrated with the capture engine through a combination of PIO (Programmable I/O) state machines, DMA channels, and interrupt handlers.

### Trigger Configuration Flow

```mermaid
graph TB
    Start["Main Application Request"] --> DriverFunc["Driver: Configure and Start Capture"]
    DriverFunc --> SelectMode["Select Appropriate Trigger Mode"]
    
    SelectMode -->|"Edge Trigger"| SetupSimple["StartCaptureSimple()"]
    SelectMode -->|"Pattern match up to 16-bits"| SetupComplex["StartCaptureComplex()"]
    SelectMode -->|"Pattern match up to 5-bits<br>Higher speed needed"| SetupFast["StartCaptureFast()"]
    SelectMode -->|"Maximum speed needed"| SetupBlast["StartCaptureBlast()"]
    
    SetupSimple --> ConfigurePIO["Configure PIO State Machine"]
    SetupComplex --> ConfigurePIO
    SetupFast --> ConfigurePIO
    SetupBlast --> ConfigurePIO
    
    ConfigurePIO --> ConfigureDMA["Configure DMA Channels"]
    ConfigureDMA --> SetupInterrupts["Set up Completion Handlers"]
    SetupInterrupts --> WaitForTrigger["Wait For Trigger Event"]
    
    WaitForTrigger --> |"Trigger Detected"| Capture["Capture Post-Trigger Data"]
    Capture --> CompleteCapture["Signal Capture Completion"]
```

### Hardware and Software Integration

The PIO state machines and DMA channels work together to implement the trigger mechanisms, with the following roles:

| Component | Role in Trigger System |
|-----------|------------------------|
| PIO State Machines | Execute specialized programs to detect trigger conditions and capture data |
| DMA Channels | Transfer captured data from PIO to memory without CPU intervention |
| IRQ Handlers | Process capture completion and transfer timestamps |
| CPU | Configure triggering parameters and process captured data |

The firmware provides a clean abstraction through functions like `StartCaptureSimple`, `StartCaptureComplex`, `StartCaptureFast`, and `StartCaptureBlast`, which configure the appropriate hardware components based on the selected trigger mode.

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:470-527]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h:17-22]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:45-47]()

## Board Compatibility and Performance Limits

Different board variants have different capabilities when it comes to trigger systems:

```mermaid
graph TD
    subgraph "Board Variants"
        Pico["Raspberry Pi Pico<br>BOARD_PICO"]
        Pico2["Raspberry Pi Pico 2<br>BOARD_PICO_2"]
        PicoW["Raspberry Pi Pico W<br>BOARD_PICO_W"]
        PicoWWiFi["Raspberry Pi Pico W WiFi<br>BOARD_PICO_W_WIFI"]
        Zero["BOARD_ZERO"]
    end
    
    Pico -->|"With TURBO_MODE"| Standard1["- MAX_FREQ: 200 MHz
                                        - MAX_BLAST_FREQ: 400 MHz
                                        - Supports complex triggers"]
    Pico -->|"Without TURBO_MODE"| Standard2["- MAX_FREQ: 100 MHz
                                           - MAX_BLAST_FREQ: 200 MHz
                                           - Supports complex triggers"]
    
    Pico2 -->|"With TURBO_MODE"| Standard1
    Pico2 -->|"Without TURBO_MODE"| Standard2
    
    PicoW --> Limited["- MAX_FREQ: 100 MHz
                      - MAX_BLAST_FREQ: 200 MHz
                      - Cannot use TURBO_MODE
                      - Supports complex triggers"]
    
    PicoWWiFi --> Limited
    
    Zero -->|"With TURBO_MODE"| Standard1
    Zero -->|"Without TURBO_MODE"| Standard2
```

### TURBO_MODE Considerations

TURBO_MODE can be enabled in the `LogicAnalyzer_Build_Settings.cmake` file, which significantly increases the maximum sampling frequencies. However:
- Not available for Pico W variants
- Involves extreme overclocking and overvolting of the microcontroller
- May affect system stability and reliability

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:3-7]()
- [Firmware/LogicAnalyzer_V2/CMakeLists.txt:46-49]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:42-131]()

## Technical Implementation Details

### PIO Programs

The trigger systems are implemented using specialized PIO programs:

| PIO Program | Purpose | Key Features |
|-------------|---------|------------|
| `POSITIVE_CAPTURE` | Detects rising edge triggers | Uses JMP PIN instruction to detect high signal |
| `NEGATIVE_CAPTURE` | Detects falling edge triggers | Uses JMP PIN instruction to detect low signal |
| `COMPLEX_TRIGGER` | Checks for bit patterns | Uses OUT and comparison logic |
| `FAST_TRIGGER` | High-speed pattern detection | Dynamically generated jump table |
| `BLAST_CAPTURE` | Maximum speed capture | Minimal 2-instruction program |

### Capture Buffering and DMA

The trigger systems work with a ping-pong DMA configuration to ensure continuous capture:

```mermaid
graph TD
    PIO["PIO State Machine"] -->|"Data"| RX_FIFO["PIO RX FIFO"]
    
    RX_FIFO -->|"Data"| DMA0["DMA Channel 0"]
    RX_FIFO -->|"Data"| DMA1["DMA Channel 1"]
    
    DMA0 -->|"Transfer"| Buffer0["Buffer Section 0"]
    DMA1 -->|"Transfer"| Buffer1["Buffer Section 1"]
    
    DMA0 -->|"Chain to"| DMA1
    DMA1 -->|"Chain to"| DMA0
    
    Buffer0 --- Buffer1
    
    DMA0 -->|"IRQ when complete"| Handler["IRQ Handler"]
    DMA1 -->|"IRQ when complete"| Handler
    
    Handler -->|"Reset buffer address"| DMA0
    Handler -->|"Reset buffer address"| DMA1
```

This circular buffering system allows for pre-trigger samples to be captured continuously while waiting for the trigger condition. When the trigger occurs, the system transitions to capturing post-trigger samples until the specified count is reached.

Sources:
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio:15-216]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:230-268]()
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:470-527]()

---

# Page: WiFi Connectivity

# WiFi Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio](Firmware/LogicAnalyzer_V2/LogicAnalyzer.pio)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c)
- [Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip](Firmware/PiMoroni Plus 2 files/PSRAM_INIT.zip)
- [Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip](Firmware/PiMoroni Plus 2 files/PersistentStorage_20230901.zip)
- [Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf](Firmware/PiMoroni Plus 2 files/Pimoroni Pico Plus 2 Schematic-1.pdf)
- [Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h](Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h)
- [Firmware/PiMoroni Plus 2 files/rp2_psram.c](Firmware/PiMoroni Plus 2 files/rp2_psram.c)
- [Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml](Software/LogicAnalyzer/LogicAnalyzer/Controls/SamplePreviewer.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MeasureDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkSettingsDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkSettingsDialog.axaml)

</details>



This page documents the WiFi connectivity features of the Logic Analyzer firmware, which enable remote control and data transfer between the device and software client. The Logic Analyzer hardware requires a Raspberry Pi Pico W or Pimoroni Pico Plus 2 with WiFi capability.

## Overview

The WiFi subsystem allows the Logic Analyzer to:
1. Connect to a local WiFi network
2. Create a TCP server for remote connections
3. Transfer capture data wirelessly to the client software
4. Receive commands from remote clients
5. Report power status information

The implementation uses the CYW43 WiFi chip available on Raspberry Pi Pico W boards and runs on the second core (core1) of the RP2040 microcontroller to avoid interfering with time-critical capture operations.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:4-13]()

## Architecture

The WiFi subsystem is designed to operate independently from the main capture engine, using an event-based architecture for inter-process communication.

### System Components

```mermaid
graph TD
    subgraph "Core0 (Main Application)"
        CaptureEngine["Capture Engine"]
        MainFirmware["Main Firmware Logic"]
        EventHandling["Event Handling"]
    end
    
    subgraph "Core1 (WiFi Core)"
        WiFiStateMachine["WiFi State Machine"]
        TCPServer["TCP Server"]
        CYW43["CYW43 Driver"]
        EventProcessing["Event Processing"]
    end
    
    subgraph "External"
        Client["Client Software"]
        AP["WiFi Access Point"]
    end
    
    MainFirmware <-->|"Events"| EventHandling
    EventHandling <-->|"frontendToWifi<br>wifiToFrontend"| EventProcessing
    EventProcessing --> WiFiStateMachine
    WiFiStateMachine --> CYW43
    CYW43 <-->|"Connect"| AP
    WiFiStateMachine --> TCPServer
    TCPServer <-->|"TCP/IP"| Client
    Client <-->|"Commands<br>Data"| AP
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:291-306]()

### Event Communication System

The Logic Analyzer uses a message-passing architecture to communicate between the capture core (core0) and WiFi core (core1). This ensures that time-sensitive capture operations are not affected by network communication.

```mermaid
sequenceDiagram
    participant FrontEnd as "Core0 (Frontend)"
    participant EventQueue as "Event Queue"
    participant WiFiCore as "Core1 (WiFi)"
    participant Client as "Remote Client"
    
    FrontEnd->>EventQueue: Push event (CONFIG_RECEIVED, SEND_DATA, etc.)
    WiFiCore->>EventQueue: Process queue
    WiFiCore->>WiFiCore: Handle event
    WiFiCore->>Client: Process client communication
    Client->>WiFiCore: Send data
    WiFiCore->>EventQueue: Push event (DATA_RECEIVED, CONNECTED, etc.)
    FrontEnd->>EventQueue: Process queue
    FrontEnd->>FrontEnd: Handle event
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:259-286](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:291-306]()

## WiFi State Machine

The WiFi subsystem operates as a state machine that manages the connection lifecycle.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> VALIDATE_SETTINGS: Boot
    VALIDATE_SETTINGS --> WAITING_SETTINGS: Invalid settings
    VALIDATE_SETTINGS --> CONNECTING_AP: Valid settings
    WAITING_SETTINGS --> VALIDATE_SETTINGS: New settings received
    CONNECTING_AP --> STARTING_TCP_SERVER: Connection success
    CONNECTING_AP --> VALIDATE_SETTINGS: Connection failure
    STARTING_TCP_SERVER --> WAITING_TCP_CLIENT: Server started
    STARTING_TCP_SERVER --> VALIDATE_SETTINGS: Server start failure
    WAITING_TCP_CLIENT --> TCP_CLIENT_CONNECTED: Client connects
    TCP_CLIENT_CONNECTED --> WAITING_TCP_CLIENT: Client disconnects
```

### States Description

| State | Description |
|-------|-------------|
| VALIDATE_SETTINGS | Verifies stored WiFi settings with checksum |
| WAITING_SETTINGS | Waits for valid WiFi configuration from user |
| CONNECTING_AP | Attempts to connect to the configured WiFi access point |
| STARTING_TCP_SERVER | Initializes TCP server on the configured port |
| WAITING_TCP_CLIENT | Waits for a client to connect to the server |
| TCP_CLIENT_CONNECTED | Handles active client connection and data transfer |

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:214-256]()

## Configuration

### WiFi Settings Structure

The WiFi settings are stored in flash memory and include:

```
struct WIFI_SETTINGS {
    uint8_t apName[33];     // WiFi access point name (null-terminated)
    uint8_t passwd[64];     // WiFi password (null-terminated)
    uint8_t ipAddress[16];  // Static IP address (null-terminated string)
    uint16_t port;          // TCP server port
    uint16_t checksum;      // Validation checksum
};
```

These settings can be configured through the software UI and are stored in flash memory for persistence across power cycles.

### Network Configuration Dialog

The software provides a dedicated dialog for configuring the device's WiFi settings:

- Access Point Name: The SSID of the WiFi network to connect to
- Password: The WiFi network password
- IP Address: Static IP address for the device
- Port: TCP port for the server (default 4045)

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkSettingsDialog.axaml:1-28]()

## Connection Process

### Connecting to an Access Point

When the Logic Analyzer starts up, it:

1. Reads WiFi settings from flash memory
2. Validates the settings with a checksum
3. Attempts to connect to the configured access point
4. Sets up the static IP address
5. Starts a TCP server on the configured port

```mermaid
flowchart TD
    A["Start"] --> B["Read settings from flash"]
    B --> C{"Validate settings<br>checksum"}
    C -->|"Invalid"| D["Wait for configuration"]
    C -->|"Valid"| E["Connect to WiFi AP"]
    E -->|"Success"| F["Configure IP address"]
    F --> G["Start TCP server"]
    G --> H["Wait for client connection"]
    E -->|"Failure"| C
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:174-186](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:189-201]()

### Client Connection

To connect to the Logic Analyzer from the client software:

1. Open the "Connect to device" dialog
2. Enter the device's IP address
3. Specify the port (default 4045)
4. Click "Accept" to establish the connection

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml:1-22]()

## Data Communication

### Event Types

Communication between the main firmware and WiFi subsystem uses these event types:

**Frontend to WiFi Events:**
- LED_ON/LED_OFF: Control the onboard LED
- CONFIG_RECEIVED: New WiFi configuration 
- SEND_DATA: Send data to the connected client
- GET_POWER_STATUS: Request power information

**WiFi to Frontend Events:**
- CYW_READY: WiFi module initialized
- CONNECTED: Client connected
- DISCONNECTED: Client disconnected
- POWER_STATUS_DATA: Contains voltage and USB status information
- DATA_RECEIVED: Data from client

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:20-24](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:259-286]()

### TCP Protocol

The Logic Analyzer implements a simple TCP-based protocol for data exchange:

1. The device creates a TCP server on the configured port
2. The client connects to this server
3. Data is exchanged as binary packets
4. The event system handles parsing and routing of data
5. Connection errors trigger a DISCONNECTED event

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:91-107](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:118-151](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:154-171]()

## Power Management

The WiFi subsystem can report the device's power status through a dedicated function:

```mermaid
flowchart TD
    A["getPowerStatus() called"] --> B["Initialize ADC"]
    B --> C["Read VSYS voltage on pin 29"]
    C --> D["Convert ADC reading to voltage"]
    D --> E["Check USB connection status"]
    E --> F["Send POWER_STATUS_DATA event"]
```

The power status includes:
- System voltage level (for battery monitoring)
- USB connection status

This allows the client software to monitor the battery level of the Logic Analyzer device when operating wirelessly.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:32-62]()

## Hardware Compatibility

The WiFi connectivity feature is available on:

1. **Raspberry Pi Pico W** - Using the onboard CYW43439 WiFi chip
2. **Pimoroni Pico Plus 2** - With RP2350 chip that includes WiFi capability

The code conditionally compiles based on the `USE_CYGW_WIFI` definition in the board settings file.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_WiFi.c:3-4](), [Firmware/PiMoroni Plus 2 files/pimoroni_pico_plus2_rp2350.h:20-31]()

## Troubleshooting

Common issues with WiFi connectivity:

1. **Cannot connect to access point**
   - Verify WiFi credentials are correct
   - Ensure the access point is within range
   - Check if the access point allows new devices

2. **TCP connection fails**
   - Verify the IP address and port configuration
   - Check if a firewall is blocking the connection
   - Ensure the device is properly connected to the WiFi network

3. **Unstable connection**
   - Position the device closer to the access point
   - Consider using a static IP to avoid DHCP issues
   - Check for interference from other devices

---

# Page: Hardware Design

# Hardware Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza](Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783](Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783)

</details>



This document provides a detailed overview of the logic analyzer's hardware architecture, key components, and design considerations. It explains the physical design of the PCB, signal paths, and component interactions that enable high-speed digital signal capture. For information about the firmware that runs on this hardware, see [Firmware Architecture](#3).

## Overview

The Logic Analyzer hardware is built around a Raspberry Pi Pico microcontroller combined with level shifters and supporting circuitry to enable high-speed digital signal capture with adjustable voltage thresholds. The hardware supports up to 24 input channels with configurable reference voltage, external triggering capabilities, and the option to chain multiple units together for expanded channel count.

```mermaid
graph TD
    subgraph "Main Components"
        U7["Raspberry Pi Pico"]
        LS["Level Shifters (6× TXU0104PWR)"]
        J1["Reference Voltage Selector"]
        J2["Input Connector (24 channels)"]
        J3J4["External Trigger Connectors"]
    end
    
    subgraph "Signal Path"
        InputSignals["Input Signals"] --> J2
        J2 --> LS
        LS --> U7
        U7 --> PIO["PIO State Machines"]
        PIO --> Memory["Capture Buffer"]
    end
    
    subgraph "Power & Reference"
        VREF["Reference Voltage"]
        PWR["Power Supply (3.3V/5V)"]
    end
    
    J1 --> VREF
    VREF --> LS
    PWR --> U7
    PWR --> LS
    J3J4 <--> U7
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:56-83]()

## Board Specifications

The logic analyzer PCB has the following specifications:

- **Dimensions**: 55.5mm × 65.0mm with 0.25mm rounded corners
- **PCB Structure**: 4-layer board (Top, Inner1, Inner2, Bottom)
- **Signal Traces**:
  - Width: 0.13mm
  - Clearance: 0.1mm
  - Maximum signal skew: 50 picoseconds (to ensure timing accuracy)

The board design optimizes signal integrity while maintaining a compact form factor suitable for desktop use.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:11-25](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:101-102]()

## Key Components

### Raspberry Pi Pico

The Raspberry Pi Pico (component U7) is the central processing unit of the logic analyzer. It features:

- RP2040 dual-core ARM Cortex M0+ processor
- Programmable I/O (PIO) state machines for high-speed sampling
- DMA controllers for efficient data movement
- USB connectivity for host communication
- 24 GPIO pins used for signal capture

The Pico's PIO modules enable precise, hardware-timed capture of multiple digital signals with minimal CPU intervention.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:56]()

### Level Shifters

The design incorporates six TXU0104PWR level shifters from Texas Instruments. These bidirectional voltage-level translators perform two critical functions:

1. Convert input signals at various voltages to the 3.3V logic levels used by the Raspberry Pi Pico
2. Protect the Pico from potentially damaging higher input voltages

Each level shifter handles 4 signals, enabling the total 24-channel capacity of the analyzer.

```mermaid
graph TD
    subgraph "Input Channels"
        DIN1["DIN1-DIN4"]
        DIN2["DIN5-DIN8"]
        DIN3["DIN9-DIN12"]
        DIN4["DIN13-DIN16"]
        DIN5["DIN17-DIN20"]
        DIN6["DIN21-DIN24"]
    end
    
    subgraph "Level Shifters"
        LS0["TXU0104PWR #0"]
        LS1["TXU0104PWR #1"]
        LS2["TXU0104PWR #2"]
        LS3["TXU0104PWR #3"]
        LS4["TXU0104PWR #4"]
        LS5["TXU0104PWR #5"]
    end
    
    subgraph "Pico GPIO Pins"
        GP1["GP2-GP5"]
        GP2["GP6-GP9"]
        GP3["GP10-GP13"]
        GP4["GP14-GP17"]
        GP5["GP18-GP21"]
        GP6["GP22-GP26"]
    end
    
    DIN1 --> LS0
    DIN2 --> LS1
    DIN3 --> LS2
    DIN4 --> LS3
    DIN5 --> LS4
    DIN6 --> LS5
    
    LS0 --> GP1
    LS1 --> GP2
    LS2 --> GP3
    LS3 --> GP4
    LS4 --> GP5
    LS5 --> GP6
    
    VREF["Reference Voltage"] --> LS0
    VREF --> LS1
    VREF --> LS2
    VREF --> LS3
    VREF --> LS4
    VREF --> LS5
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:33-53](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:104-162]()

### Connectors

The logic analyzer features several connectors:

| Designator | Part Number     | Function                          |
|------------|-----------------|-----------------------------------|
| J1         | SK13D07VG5      | Reference voltage selection switch |
| J2         | C97095          | 32-pin main signal input connector |
| J3         | PM254-1-03-W-8.5| External trigger input            |
| J4         | DZ254W-11-03-65 | External trigger output           |

The J2 connector provides the interface for all 24 input channels and power connections. J3 and J4 enable trigger chaining between multiple units.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:59-62](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783:1-20]()

### Signal Channel Routing

The 24 input channels are carefully routed from the J2 connector through the level shifters to the Raspberry Pi Pico's GPIO pins with specific attention to timing constraints:

1. Each input channel (DIN1-DIN24) connects to a pin on the J2 connector
2. Signals pass through the TXU0104PWR level shifters
3. Level-shifted signals (DOUT1-DOUT24) connect to the Pico's GPIO pins (GP2-GP26)

The PCB layout enforces timing constraints to limit signal skew between channels to 50 picoseconds, ensuring accurate relative timing measurements.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:104-162](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:124-133]()

## Reference Voltage System

One key feature of the logic analyzer is its configurable reference voltage system:

```mermaid
graph LR
    subgraph "Reference Selection"
        J1["J1 Selector Switch"]
        J1p1["J1.p1: Position 1"]
        J1p2["J1.p2: Position 2"]
        J1p3["J1.p3: Position 3"]
    end
    
    subgraph "Voltage Sources"
        EXT_VREF["External VREF (J2.p3)"]
        POWER_3V3["3.3V Supply"]
        POWER_5V["5V Supply"]
    end
    
    subgraph "Level Shifters"
        LS_VCCA["Level Shifter VCCA Pins"]
    end
    
    J1p1 --> EXT_VREF
    J1p2 --> VREF["VREF Network"]
    J1p3 --> POWER_3V3
    
    VREF --> LS_VCCA
```

The reference voltage selection allows:
- Using 3.3V as the logic threshold
- Using 5V as the logic threshold
- Using an external reference voltage supplied via J2.p3

This flexibility enables the analyzer to work with different logic families (3.3V, 5V, 1.8V, etc.) without modification.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:72-76]()

## Trigger System

The logic analyzer includes a versatile triggering system that supports both internal pattern-based triggering and external trigger signals.

```mermaid
graph TD
    subgraph "External Connections"
        J2p4["J2.p4: External Trigger Input"]
        J3p1["J3.p1: Trigger Chain Input"]
        J4p1["J4.p1: Trigger Chain Output"]
    end
    
    subgraph "Trigger Components"
        D1["D1: LL4148 Diode"]
        R1["R1: 8.2kΩ Pull-up"]
        R2["R2: 100kΩ Pull-down"]
    end
    
    subgraph "Pico Connections"
        GP0["GP0"]
        GP1["GP1"]
    end
    
    J2p4 --> D1
    D1 --> EXT_CHAIN["EXT_CHAIN Network"]
    J3p1 --> EXT_CHAIN
    EXT_CHAIN --> J4p1
    
    EXT_CHAIN --> GP0
    GP0 --> GP1
    
    EXT_CHAIN --> R1
    R1 --> PWR3V3["3.3V"]
    
    J2p4 --> R2
    R2 --> GND["Ground"]
```

This circuit enables several triggering options:
1. Internal trigger from the Pico based on captured data patterns
2. External trigger via the J2.p4 input
3. Daisy-chaining multiple units via J3 (input) and J4 (output)

The diode D1 prevents backflow, while the resistors provide appropriate pull-up/pull-down for reliable signal detection.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:65-69](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:88-92]()

## Power Distribution

The logic analyzer has two primary power domains:

1. **3.3V Domain**:
   - Powers the Raspberry Pi Pico
   - Provides logic-side power to all level shifters (VCCB pins)
   - Available on J1.p3, J2.p7, J2.p8

2. **5V Domain**:
   - Connected to the Pico's VBUS
   - Available on J1.p4, J2.p5, J2.p6

Each level shifter has a 100nF decoupling capacitor on both the VCCA and VCCB sides to reduce power supply noise and ensure reliable operation.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:79-81](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:95-99]()

## PCB Layout Design

The PCB layout is organized to optimize signal integrity and usability:

```mermaid
graph TD
    subgraph "Top View Layout"
        J2["Input Connector J2\n(Right Edge)"]
        LS["Level Shifters\n(Center)"]
        PICO["Raspberry Pi Pico\n(Left)"]
        TRIG["Trigger Circuit\n(Bottom Left)"]
        J1["VREF Switch J1\n(Top Left)"]
        J3J4["Trigger Chain J3/J4\n(Bottom)"]
    end
    
    J2 --> LS
    LS --> PICO
    J1 --> LS
    J3J4 --> TRIG
    TRIG --> PICO
```

Key layout considerations include:
- Short, direct traces between input connector and level shifters
- Careful trace length matching to maintain signal timing
- Ground planes for signal integrity and noise reduction
- Easily accessible connectors for test probes and external triggers

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb:187-1350]()

## Signal Integrity Features

Several design features ensure the accuracy of captured signals:

1. **Controlled impedance traces** for all data lines
2. **Dedicated routing structures** for capture data lines with specific width and clearance requirements
3. **Careful trace length matching** to minimize timing skew between channels
4. **Timing constraints** that limit channel-to-channel skew to 50 picoseconds
5. **Decoupling capacitors** on all level shifters

These design elements work together to provide reliable signal capture even at high sampling rates.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:13-25](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:95-99](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:101-133]()

## Expansion Capabilities

The hardware supports expanding beyond the 24 channels of a single unit through:

1. **Trigger Chaining**: Multiple logic analyzers can be synchronized via the J3 and J4 connectors
2. **External Reference Sharing**: Common voltage reference can be shared between units
3. **Software Coordination**: The [MultiAnalyzerDriver](#2.3) in the software can coordinate multiple units

This expansion capability allows the system to scale to handle more complex digital systems with higher channel counts.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:88-92]()

## Design Considerations and Trade-offs

Several key trade-offs were made in the hardware design:

1. **Channel Count vs. Board Size**: The 24-channel design balances analysis capability with PCB size constraints
2. **Input Protection**: Level shifters provide protection while maintaining signal integrity
3. **Sample Rate vs. Channel Count**: Higher channel counts require sharing PIO resources, which affects maximum sample rates
4. **Power Consumption**: Balancing performance with power requirements for USB-powered operation

These trade-offs result in a versatile, portable logic analyzer capable of analyzing a wide range of digital systems while remaining cost-effective and easy to use.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:33-162]()

---

# Page: Main PCB Design

# Main PCB Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/design-info/physical-layout.design)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/fp-lib-table)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design-backups/jitx-design-2024-09-26_214040.zip)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pcb)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro](Electronics/LogicAnalyzer/LogicAnalyzerV2/designs/jitx-design/kicad/jitx-design.kicad_pro)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza](Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783](Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783)

</details>



The Main PCB is the core hardware component of the Logic Analyzer system, providing the physical interface between external digital signals and the processing capabilities of the Raspberry Pi Pico microcontroller. This page documents the PCB design, components, and functionality to help users understand the hardware architecture and capabilities.

## Overview

The Logic Analyzer PCB is designed around the Raspberry Pi Pico microcontroller with level shifting circuitry to accommodate various input voltage levels. The board features:

- 24 input channels with configurable voltage levels
- External trigger input/output capability
- Selectable reference voltage
- Daisy-chain capability for multi-device operation
- Compact form factor (55.5mm × 65.0mm)

```mermaid
graph TD
    subgraph "Logic Analyzer Main PCB"
        PicoMCU["Raspberry Pi Pico (U7)"]
        LevelShifters["Level Shifters (6× TXU0104PWR)"]
        DataInput["32-pin Input Connector (J2)"]
        RefVoltage["VREF Switch (J1)"]
        TrigIn["Trigger Chain In (J3)"]
        TrigOut["Trigger Chain Out (J4)"]
        TriggerCircuit["Trigger Circuit (D1, R1, R2)"]
    end
    
    DataInput -->|"24 digital inputs"| LevelShifters
    LevelShifters -->|"24 level-shifted signals"| PicoMCU
    RefVoltage -->|"Selectable VREF"| LevelShifters
    TrigIn --> TriggerCircuit
    TriggerCircuit --> PicoMCU
    PicoMCU --> TrigOut
    
    class PicoMCU,LevelShifters,DataInput primary
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:10-182]()

## Board Layout and Components

The PCB uses a 4-layer design with dimensions of 55.5mm × 65.0mm and rounded corners (0.25mm radius). The design prioritizes signal integrity for high-speed digital capture with careful trace routing and proper grounding.

### Key Components

1. **Raspberry Pi Pico (U7)**: The main controller that runs the capture firmware, processes trigger events, and communicates with the host computer.

2. **Level Shifters**: Six TXU0104PWR ICs from Texas Instruments, each handling 4 channels (24 channels total). These bidirectional level shifters convert between the input signal voltage and the 3.3V logic used by the Pico.

3. **Connectors**:
   - **J1**: Reference voltage selection switch (SK13D07VG5)
   - **J2**: 32-pin main input connector (C97095) for signal inputs, power, and trigger
   - **J3**: 3-pin trigger chain input connector (PM254-1-03-W-8.5)
   - **J4**: 3-pin trigger chain output connector (DZ254W-11-03-65)

4. **Trigger Circuit**: Consists of diode D1 (LL4148), pull-up resistor R1 (8.2kΩ), and pull-down resistor R2 (100kΩ) for external trigger signal conditioning.

5. **Decoupling Capacitors**: 100nF capacitors for each level shifter to ensure stable operation.

```mermaid
graph TB
    subgraph "Component Placement"
        J1["J1: VREF Switch"]
        J2["J2: 32-pin Input Header"]
        J3["J3: Trigger In"]
        J4["J4: Trigger Out"]
        U7["U7: Raspberry Pi Pico"]
        
        subgraph "Level Shifters"
            U1["Shifter 1: Channels 1-4"]
            U2["Shifter 2: Channels 5-8"]
            U3["Shifter 3: Channels 9-12"]
            U4["Shifter 4: Channels 13-16"]
            U5["Shifter 5: Channels 17-20"]
            U6["Shifter 6: Channels 21-24"]
        end
        
        D1["D1: Trigger Diode"]
        R1["R1: 8.2kΩ"]
        R2["R2: 100kΩ"]
    end
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:33-54](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:56-65](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:95-98]()

## Signal Routing

The PCB employs careful signal routing to maintain signal integrity at high capture speeds. 

### Data Path

1. External signals enter through the J2 connector
2. Signals route to level shifter inputs
3. Level shifters convert signals to 3.3V logic
4. Level-shifted signals route to Raspberry Pi Pico GPIO pins
5. Pico captures and processes the signals

Signal routing is optimized for minimal timing skew between channels, with the design ensuring a maximum skew of ±50 picoseconds between any channels.

```mermaid
graph LR
    J2["J2\nInput Connector"] -->|"DIN1-DIN24"| LS["Level Shifters\nTXU0104PWR"]
    VREF["VREF\nReference Voltage"] --> LS
    LS -->|"DOUT1-DOUT24"| PICO["Raspberry Pi\nPico GPIO2-GPIO26"]
    
    TRIG_IN["J3\nTrigger In"] --> GP0["Pico\nGP0"]
    GP1["Pico\nGP1"] --> TRIG_OUT["J4\nTrigger Out"]
    EXT_TRIG["J2.4\nExt Trigger"] --> D1["D1\nLL4148"] --> R1["R1\n8.2kΩ"] --> GP0
    D1 --> R2["R2\n100kΩ"] --> GND["GND"]
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:104-163]()

### Routing Constraints

The PCB design implements specific routing constraints to ensure signal integrity:

- Data line trace width: 0.13mm
- Minimum clearance: 0.1mm
- Signal velocity: 0.19×10¹² mm/s
- Max insertion loss: 0.008 dB/mm @ 1GHz

These parameters are critical for maintaining signal fidelity at high sample rates.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:13-25]()

## Power Distribution

The PCB distributes power through several power nets:

1. **POWER_3v3**: 3.3V supply from the Pico, powers:
   - Level shifter VCCB (output side)
   - Level shifter Output Enable (OE) pins
   - External 3.3V pins on connectors J1 and J2

2. **POWER_5v**: 5V supply from the Pico VBUS, powers:
   - External 5V pins on connectors J1 and J2

3. **VREF**: Reference voltage for level shifter inputs, can be:
   - Internal 3.3V from Pico
   - External reference from J1

4. **GND**: Common ground for all components

```mermaid
graph TD
    PICO["Raspberry Pi Pico"] -->|"3.3V"| P3V3["POWER_3v3"]
    PICO -->|"5V (VBUS)"| P5V["POWER_5v"]
    
    P3V3 --> LS_VCCB["Level Shifter VCCB\n(Output Side)"]
    P3V3 --> LS_OE["Level Shifter OE\n(Output Enable)"]
    P3V3 --> J1_3V3["J1 Pin 3\n(3.3V Out)"]
    P3V3 --> J2_3V3["J2 Pins 7-8\n(3.3V Out)"]
    
    P5V --> J1_5V["J1 Pin 4\n(5V Out)"]
    P5V --> J2_5V["J2 Pins 5-6\n(5V Out)"]
    
    J1_VREF["J1 Pin 2\n(VREF Selection)"] --> VREF["VREF Net"]
    EXT_VREF["J1 Pin 1\n(External VREF)"] --> J2_EXTVREF["J2 Pin 3\n(External VREF)"]
    
    VREF --> LS_VCCA["Level Shifter VCCA\n(Input Side)"]
    
    GND["GND"] -.-> Components["All Components"]
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:72-86]()

## Trigger Circuitry

The Logic Analyzer includes a trigger subsystem that allows synchronizing captures between multiple devices or with external events.

### Trigger Chain

The trigger chain allows multiple Logic Analyzer devices to be connected in series, enabling synchronized capture across more than 24 channels.

- **Trigger Input (J3)**: Receives trigger signal from previous device in the chain
- **Trigger Output (J4)**: Sends trigger signal to next device in the chain
- **Internal Connection**: GP0 → GP1 on the Pico for trigger signal processing

### External Trigger

The external trigger input allows triggering from external events:

- **Input**: External trigger signal on J2 pin 4
- **Conditioning**: Diode D1 (LL4148) prevents backflow
- **Pull-up**: R1 (8.2kΩ) provides pull-up to the trigger line
- **Pull-down**: R2 (100kΩ) ensures defined state when not triggered

```mermaid
graph LR
    J3["J3\nTrigger In"] -->|"Pin 1"| GP0["Pico GP0"]
    GP0 --> GP1["Pico GP1"]
    GP1 -->|"Pin 1"| J4["J4\nTrigger Out"]
    
    EXT_TRIG["J2 Pin 4\nExt Trigger"] --> D1A["D1 Anode"]
    D1A --> D1C["D1 Cathode"]
    D1C --> R2["R2\n100kΩ"]
    R2 --> GND["GND"]
    
    D1A --> R1["R1\n8.2kΩ"] --> GP0
    
    J3 -->|"Pin 3"| GND
    J4 -->|"Pin 3"| GND
```

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:87-92]()

## Connector Pinouts

### J1: Reference Voltage Selection

A 3-position switch with center-off that selects the reference voltage source:

| Pin | Function |
|-----|----------|
| 1   | External VREF Input |
| 2   | VREF Output to Level Shifters |
| 3   | 3.3V from Pico |
| 4   | 5V from Pico VBUS |
| 5-6 | Mechanical mounting pins |

Position 1: External VREF → Level Shifters  
Position 2: Off/Disconnected  
Position 3: 3.3V from Pico → Level Shifters  

### J2: Main Input Connector

32-pin dual-row header providing all inputs and power connections:

| Pin | Function | Pin | Function |
|-----|----------|-----|----------|
| 1   | GND      | 2   | GND      |
| 3   | EXT_VREF | 4   | EXT_TRIG |
| 5   | 5V       | 6   | 5V       |
| 7   | 3.3V     | 8   | 3.3V     |
| 9   | DIN24    | 10  | DIN23    |
| 11  | DIN22    | 12  | DIN21    |
| 13  | DIN20    | 14  | DIN19    |
| 15  | DIN18    | 16  | DIN17    |
| 17  | DIN16    | 18  | DIN15    |
| 19  | DIN14    | 20  | DIN13    |
| 21  | DIN12    | 22  | DIN11    |
| 23  | DIN10    | 24  | DIN9     |
| 25  | DIN8     | 26  | DIN7     |
| 27  | DIN6     | 28  | DIN5     |
| 29  | DIN4     | 30  | DIN3     |
| 31  | DIN2     | 32  | DIN1     |

### J3/J4: Trigger Chain Connectors

3-pin headers for daisy-chaining multiple Logic Analyzer devices:

| Pin | J3 Function    | J4 Function    |
|-----|----------------|----------------|
| 1   | Trigger In     | Trigger Out    |
| 2   | Not Connected  | Not Connected  |
| 3   | GND            | GND            |

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:58-62](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/parts-db/C-833013783:1-815]()

## Design Considerations

### Signal Integrity

The design employs several techniques to maintain signal integrity:

1. **Controlled Trace Impedance**: Specific trace geometries for consistent impedance
2. **Timing Constraints**: Maximum skew of ±50ps between any channels 
3. **Decoupling**: 100nF capacitors on each level shifter power pin
4. **Ground Planes**: Solid ground planes on the top and bottom layers

### Level Shifting

The TXU0104PWR level shifters provide bidirectional level conversion with the following characteristics:

- Support for any input voltage from 1.2V to 5.5V
- Fast signal propagation (max 5ns delay)
- No direction control needed (auto-sensing)
- 24mA output drive capability

This allows the Logic Analyzer to safely interface with a wide range of logic families including TTL, CMOS, LVCMOS, etc.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:101](), [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:164-166]()

## Expansion Capabilities

The Logic Analyzer PCB is designed to work with the [StackLink Connector](#4.2) expansion board for connecting multiple analyzer boards together. This enables capturing more than 24 channels simultaneously while maintaining precise synchronization between all channels.

Sources: [Electronics/LogicAnalyzer/LogicAnalyzerV2/main.stanza:87-92]()

---

# Page: StackLink Connector

# StackLink Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_074224.zip](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_074224.zip)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_075323.zip](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_075323.zip)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_080416.zip](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_080416.zip)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_120352.zip](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_120352.zip)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_222729.zip](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink-backups/StackLink-2024-11-28_222729.zip)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_pcb](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_pcb)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_prl](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_prl)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_pro](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_pro)
- [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_sch](Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_sch)
- [Electronics/LogicAnalyzer/StackLink/StackLink/fp-info-cache](Electronics/LogicAnalyzer/StackLink/StackLink/fp-info-cache)
- [Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs](Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs)
- [Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs](Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs)

</details>



The StackLink Connector is a specialized hardware component designed to connect multiple Logic Analyzer boards in a stacked configuration, enabling synchronized multi-device operation. This page details the connector's hardware design, software integration, and configuration process to create a unified multi-analyzer system.

For information about the main PCB design, see [Main PCB Design](#4.1).

## Hardware Design

The StackLink is a small PCB board that provides electrical connections between stacked Logic Analyzer boards. It features a simple 3-pin connector interface that allows signal coordination and communication between boards in a master-slave hierarchy.

### Physical Layout

The board includes a 3-pin connector (J1) with pins for synchronization and communication:

```mermaid
graph TD
    subgraph "StackLink Connector"
        J1["Connector J1"]
        Pin1["Pin 1 (Net 2)"]
        Pin2["Pin 2 (Net 3)"]
        Pin3["Pin 3 (Net 1)"]
        
        J1 --- Pin1
        J1 --- Pin2
        J1 --- Pin3
    end
```

Sources: [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_sch]()

### Stacking Configuration

When multiple Logic Analyzer boards are connected, they form a vertical stack with one board designated as the master and others as slaves:

```mermaid
graph TD
    subgraph "Stacked Configuration"
        Board1["Logic Analyzer Board (Master)"]
        Board2["Logic Analyzer Board (Slave 1)"]
        Board3["Logic Analyzer Board (Slave 2)"]
        
        SL1["StackLink"]
        SL2["StackLink"]
        SL3["StackLink"]
        
        Board1 --- SL1
        SL1 --- Board2
        Board2 --- SL2
        SL2 --- Board3
        Board3 --- SL3
    end
```

Sources: [Electronics/LogicAnalyzer/StackLink/StackLink/StackLink.kicad_pcb]()

## Software Integration

The Logic Analyzer software includes built-in support for detecting and configuring multiple devices connected via StackLink connectors.

### Device Detection System

The system automatically detects all connected Logic Analyzer devices using the `DeviceDetector` class:

```mermaid
graph TD
    subgraph "Device Detection Flow"
        DD["DeviceDetector.Detect()"]
        DW["DetectWindows()"]
        DL["DetectLinux()"]
        DD --> OS{"OS Platform?"}
        OS -->|Windows| DW
        OS -->|Linux| DL
        DW --> Devices["DetectedDevice[]"]
        DL --> Devices
    end
```

Key detection parameters:
* Vendor ID (VID): 1209
* Product ID (PID): 3020

Sources: [Software/LogicAnalyzer/SharedDriver/DeviceDetector.cs:29-43]()

### Multi-Device Configuration

When multiple devices are detected, the `MultiComposeDialog` provides an interface for configuring the master-slave relationship:

```mermaid
sequenceDiagram
    participant User
    participant UI as "MultiComposeDialog"
    participant Detector as "DeviceDetector"
    participant Driver as "LogicAnalyzerDriver"
    participant Config as "KnownDevice"
    
    User->>UI: Launch multi-device setup
    UI->>Detector: DeviceDetector.Detect()
    Detector-->>UI: Return DetectedDevice[]
    UI->>User: Display detected devices
    
    loop For each device
        User->>UI: Select device
        UI->>Driver: Create LogicAnalyzerDriver
        UI->>Driver: Blink()
        Driver-->>User: Device LEDs blink for identification
        User->>UI: Assign role (Master/Slave)
    end
    
    User->>UI: Save configuration
    UI->>Config: Create KnownDevice with assigned roles
    UI-->>User: Configuration saved for future use
```

Sources: 
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs:62-96]()
- [Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs:8-19]()

## Role Assignment and Device Management

The `MultiComposeDialog` interface allows assigning specific roles to each detected device:

| Role | Description | Assignment Index |
|------|-------------|------------------|
| Master | Primary control device | 0 |
| Slave 1 | First auxiliary device | 1 |
| Slave 2 | Second auxiliary device | 2 |
| ... | Additional slaves | ... |

Each device is identified by its serial number and assigned a specific role in the stack. The system automatically assigns indices based on the selected role:

```mermaid
graph TD
    subgraph "Device Role Management"
        DA["DetectedDevice Array"]
        MD["MultiComposeDialog"]
        KD["KnownDevice"]
        MAD["MultiAnalyzerDriver"]
        
        DA --> MD
        MD -->|"Assign roles"| KD
        KD -->|"Configure"| MAD
    end
```

Sources: 
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs:22-46]()
- [Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs:14-18]()

## Usage Procedure

To set up a multi-device configuration using StackLink connectors:

1. **Physical Connection**: 
   * Stack multiple Logic Analyzer boards using StackLink connectors
   * Connect each board to USB ports on your computer

2. **Software Configuration**:
   * Launch the Logic Analyzer application
   * Open the multi-device setup dialog
   * For each detected device:
     * Select the device in the list
     * Identify the physical hardware by using the Blink function
     * Assign the appropriate role (Master/Slave)
   * Save the configuration

3. **Operation**:
   * The software will recognize and utilize all connected boards as a unified system
   * The master board will coordinate timing and operations across all connected boards
   * The capture interface will display channels from all devices in a single unified view

Sources:
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml:1-36]()
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs:98-147]()

## Device Identification Mechanism

To help identify which physical device corresponds to which entry in the software, the system includes a visual identification feature:

```mermaid
sequenceDiagram
    participant User
    participant UI as "MultiComposeDialog"
    participant Driver as "LogicAnalyzerDriver"
    participant Board as "Physical Device"
    
    User->>UI: Select device in list
    UI->>Driver: Create LogicAnalyzerDriver(device.PortName)
    UI->>Driver: Blink()
    Driver->>Board: Send blink command
    Board->>User: LEDs flash for visual identification
```

This feature makes it easy to correctly assign roles when working with multiple identical-looking devices.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/MultiComposeDialog.axaml.cs:110-135]()

## Configuration Storage

Once configured, the device arrangement is saved in a `KnownDevice` structure that contains:

* Serial numbers of all devices
* Order/role assignments for each device

This allows the system to automatically recognize and configure the same devices in future sessions.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Classes/KnownDevice.cs:9-18]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore](Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore)
- [Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json](Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json)
- [Software/LogicAnalyzer/LogicAnalyzer.sln](Software/LogicAnalyzer/LogicAnalyzer.sln)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml)
- [Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml)

</details>



This document provides essential information for developers who want to contribute to the Logic Analyzer project. It covers environment setup, build instructions for both software and firmware components, and development workflows. For detailed usage information, refer to the [Software Architecture](#2) and [Firmware Architecture](#3) sections.

## Development Environment Setup

Before beginning development on the Logic Analyzer project, you'll need to set up your environment with the appropriate tools.

### Software Development Prerequisites

- **IDE**: Visual Studio 2022 or Visual Studio Code
- **SDK**: .NET 8.0 SDK or later
- **Source Control**: Git
- **Python**: Python 3.x (required for protocol decoders)

### Firmware Development Prerequisites

- **Raspberry Pi Pico SDK**: Required for building firmware
- **Build Tools**: CMake and GCC ARM toolchain
- **Hardware Tools**: A method to flash the Raspberry Pi Pico (USB)

## Repository Structure

The Logic Analyzer codebase is organized into several key components that work together to provide the complete system functionality.

```mermaid
graph TD
    subgraph "Repository"
        Root["logicanalyzer/"] --> Software["Software/"]
        Root --> Firmware["Firmware/"]
        Root --> Electronics["Electronics/"]
        Root --> Docs["Documentation/"]
    end
    
    subgraph "Software Components"
        Software --> SolutionFile["LogicAnalyzer.sln"]
        SolutionFile --> MainApp["LogicAnalyzer/"]
        SolutionFile --> Driver["SharedDriver/"]
        SolutionFile --> SDL["SignalDescriptionLanguage/"]
        SolutionFile --> CLI["TerminalCapture/"]
    end
    
    subgraph "Firmware Components"
        Firmware --> MainFirmware["LogicAnalyzer/"]
        Firmware --> FirmwareV2["LogicAnalyzer_V2/"]
    end
    
    subgraph "Hardware Components"
        Electronics --> PCBDesign["LogicAnalyzer/"]
        Electronics --> PCBDesignV2["LogicAnalyzerV2/"]
        Electronics --> StackLinkBoard["StackLink/"]
    end
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer.sln:6-18](), [.gitignore:369-370]()

## Building the Software

The Logic Analyzer software is a cross-platform .NET application built with Avalonia UI. It supports Windows, Linux, and macOS on both x64 and ARM architectures.

### Building with Visual Studio

1. Open `Software/LogicAnalyzer/LogicAnalyzer.sln` in Visual Studio
2. Set your desired configuration (Debug/Release)
3. Build the solution (Build → Build Solution or F6)

### Building with .NET CLI

```bash
# Build the entire solution
cd Software/LogicAnalyzer
dotnet build

# Run the main application
cd LogicAnalyzer
dotnet run
```

### Cross-Platform Publishing

The project includes publishing profiles for all supported platforms:

| Platform | Architecture | Profile Name |
|----------|--------------|--------------|
| Windows  | x64          | Windows      |
| Windows  | ARM64        | Windows-Arm64|
| Linux    | x64          | Linux        |
| Linux    | ARM64        | Linux-Arm64  |
| Linux    | ARM          | Linux-Arm    |
| macOS    | x64          | MacOSX       |
| macOS    | ARM64        | MacOSX-Arm64 |

To publish for a specific platform:

```bash
dotnet publish Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj -p:PublishProfile=Windows
```

The output will be in the `bin/Release/net8.0/publish/{platform}` directory.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml:7-17](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml:7-16](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml:7-16]()

### Protocol Decoders Integration

The Logic Analyzer software integrates with protocol decoders based on Sigrok's decoder framework. When publishing the application, decoders are automatically copied to the output directory by a post-publish task:

```mermaid
graph LR
    subgraph "Build Process"
        Build["Build Application"] --> Publish["Publish Application"]
        Publish --> CopyDecoders["Copy Protocol Decoders"]
    end
    
    subgraph "Output Structure"
        OutputDir["publish/{platform}/"] --> AppFiles["Application Files"]
        OutputDir --> DecodersDir["decoders/"]
    end
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:65-70]()

## Building the Firmware

The firmware runs on a Raspberry Pi Pico microcontroller and handles the high-speed data capture and processing.

### Setting Up the Pico SDK

1. Clone the official Raspberry Pi Pico SDK:
   ```bash
   git clone https://github.com/raspberrypi/pico-sdk.git
   cd pico-sdk
   git submodule update --init
   ```

2. Set the `PICO_SDK_PATH` environment variable to point to your SDK directory:
   ```bash
   # For Linux/macOS
   export PICO_SDK_PATH=/path/to/pico-sdk
   
   # For Windows (Command Prompt)
   set PICO_SDK_PATH=C:\path\to\pico-sdk
   
   # For Windows (PowerShell)
   $env:PICO_SDK_PATH="C:\path\to\pico-sdk"
   ```

### Building the Firmware

```bash
cd Firmware/LogicAnalyzer
mkdir build
cd build
cmake ..
make
```

After building, you'll have a `.uf2` file that can be flashed to the Raspberry Pi Pico.

### Flashing the Firmware

1. Hold the BOOTSEL button on the Raspberry Pi Pico
2. Connect the Pico to your computer via USB
3. Release the BOOTSEL button
4. The Pico will mount as a mass storage device
5. Copy the `.uf2` file to the mounted Pico drive
6. The Pico will automatically reboot with the new firmware

Sources: [.gitignore:369-370]()

## Development Workflow

The recommended workflow for contributing to the Logic Analyzer project follows standard GitHub practices:

```mermaid
sequenceDiagram
    participant Developer
    participant Local as "Local Repository"
    participant Fork as "Your GitHub Fork"
    participant Upstream as "Main Repository"
    
    Developer->>Upstream: Fork repository on GitHub
    Developer->>Local: Clone your fork locally
    Developer->>Local: Create feature branch
    note over Developer, Local: git checkout -b feature/your-feature-name
    Developer->>Local: Make changes and commit
    Developer->>Local: Test changes
    Developer->>Fork: Push changes to your fork
    note over Developer, Fork: git push origin feature/your-feature-name
    Developer->>Upstream: Create Pull Request
    Upstream->>Upstream: Code review process
    Upstream->>Upstream: Merge PR if approved
    Developer->>Local: Sync with upstream
    note over Developer, Local: git fetch upstream<br>git checkout main<br>git merge upstream/main
```

### Testing Your Changes

- **Software Changes**: Test with both the UI application and the command-line tool
- **Firmware Changes**: Test with actual hardware across various capture modes and speeds
- **Protocol Decoders**: Test with sample captures containing the target protocol data

### Code Style Guidelines

- Follow the existing C# code style in the software components
- Follow the existing C/C++ style in the firmware components
- Add appropriate comments for complex functionality
- Maintain backwards compatibility when possible

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:22-24]()

## Troubleshooting Common Issues

### Software Build Issues

- **Missing NuGet packages**: Run `dotnet restore` to restore required packages
- **Avalonia UI issues**: Ensure you're using Avalonia 11.2.3 as specified in [LogicAnalyzer.csproj:29-35]()
- **Python issues with protocol decoders**: Check the Python initialization log at `PythonInitLog.txt`

### Firmware Build Issues

- **SDK path not found**: Verify your `PICO_SDK_PATH` environment variable is correctly set
- **Build directory artifacts**: Clean the build directory (`rm -rf build/*`) and rebuild
- **PIO program issues**: Ensure your PIO assembly is correctly formatted

Sources: [.gitignore:374-381]()

## Contributing to Documentation

Good documentation is critical for the project. When making changes:

1. Update inline code comments for any modified code
2. Update relevant wiki pages for feature changes
3. For major changes, consider adding diagrams to explain the architecture or workflows

## Getting Help

If you encounter issues not covered in this guide:

1. Check the [GitHub repository](https://github.com/gusmanb/logicanalyzer) for existing issues
2. Reach out to the community through the project's GitHub discussions
3. For specific technical questions, refer to the [Software Architecture](#2) and [Firmware Architecture](#3) documentation

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:22-24]()

---

# Page: Building the Software

# Building the Software

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore](Electronics/LogicAnalyzer/LogicAnalyzerV2/.gitignore)
- [Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json](Software/LogicAnalyzer/CLCapture/Properties/launchSettings.json)
- [Software/LogicAnalyzer/LogicAnalyzer.sln](Software/LogicAnalyzer/LogicAnalyzer.sln)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs](Software/LogicAnalyzer/LogicAnalyzer/Dialogs/NetworkDialog.axaml.cs)
- [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj](Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows-Arm64.pubxml)
- [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml](Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml)
- [Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml](Software/LogicAnalyzer/TerminalCapture/Properties/PublishProfiles/Linux-Arm.pubxml)

</details>



This document provides detailed instructions for building the Logic Analyzer desktop application from source code. It covers the prerequisites, building process, and cross-platform deployment options. For instructions on building the firmware, see [Building the Firmware](#5.2).

## Prerequisites

To build the Logic Analyzer software, you need the following tools and dependencies:

- **.NET 8 SDK** or newer
- **Git** for source code management
- **Visual Studio 2022** (Windows) or **Visual Studio Code** (cross-platform)
- **Python 3.8+** (for Sigrok protocol decoder functionality)

## Solution Structure

The Logic Analyzer software consists of a .NET solution with multiple projects:

```mermaid
graph TD
    Solution["LogicAnalyzer.sln"] --> LogicAnalyzer["LogicAnalyzer.csproj<br>(Main UI Application)"]
    Solution --> SharedDriver["SharedDriver.csproj<br>(Hardware Abstraction Layer)"]
    Solution --> SignalDescriptionLanguage["SignalDescriptionLanguage.csproj<br>(Signal Analysis)"]
    Solution --> TerminalCapture["TerminalCapture.csproj<br>(Command Line Tool)"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer.sln:6-18]()

## Project Dependencies

The main application depends on several libraries and components:

```mermaid
graph LR
    LogicAnalyzer["LogicAnalyzer<br>(Main Application)"] --> SharedDriver["SharedDriver<br>(Hardware Communication)"]
    LogicAnalyzer --> SignalDescriptionLanguage["SignalDescriptionLanguage<br>(Signal Analysis)"]
    LogicAnalyzer --> AvaloniaUI["Avalonia UI<br>(Cross-platform GUI)"]
    LogicAnalyzer --> PythonNet["PythonNet<br>(Protocol Decoders)"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:29-43](), [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:44-47]()

## Building the Solution

### Using Visual Studio (Windows)

1. Open the solution file `Software/LogicAnalyzer/LogicAnalyzer.sln` in Visual Studio 2022
2. Select the desired build configuration (Debug/Release)
3. Build the solution by pressing F6 or using the Build menu

### Using .NET CLI (Cross-platform)

For building on any platform with the .NET CLI:

```bash
# Navigate to the solution directory
cd Software/LogicAnalyzer

# Build the solution
dotnet build

# Run the application
dotnet run --project LogicAnalyzer
```

## Cross-Platform Publishing

The Logic Analyzer application can be published for various platforms using predefined publish profiles.

### Available Platforms

| Platform | Architecture | Publish Profile |
|----------|--------------|-----------------|
| Windows  | x64          | Windows.pubxml  |
| Windows  | ARM64        | Windows-Arm64.pubxml |
| Linux    | x64          | Linux.pubxml    |
| Linux    | ARM          | Linux-Arm.pubxml |
| Linux    | ARM64        | Linux-Arm64.pubxml |
| macOS    | x64          | MacOSX.pubxml   |
| macOS    | ARM64        | MacOSX-Arm64.pubxml |

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/]()

### Publishing Process

The publishing process creates self-contained applications that include all necessary dependencies:

```mermaid
flowchart TD
    A["Source Code"] --> B["dotnet publish command"]
    B --> C{"Select Target Platform"}
    C --> D["Windows (x64/ARM64)"]
    C --> E["Linux (x64/ARM/ARM64)"]
    C --> F["macOS (x64/ARM64)"]
    D --> G["Self-contained .exe<br>with dependencies"]
    E --> H["Self-contained binary<br>with dependencies"]
    F --> I["Self-contained .app<br>with dependencies"]
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX.pubxml]()

### Publishing from Visual Studio

1. Right-click on the LogicAnalyzer project in Solution Explorer
2. Select "Publish"
3. Choose the appropriate publish profile
4. Click "Publish"

### Publishing from .NET CLI

```bash
# Publish for Windows (x64)
dotnet publish Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj -p:PublishProfile=Windows

# Publish for Linux (x64)
dotnet publish Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj -p:PublishProfile=Linux

# Publish for macOS (ARM64/Apple Silicon)
dotnet publish Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj -p:PublishProfile=MacOSX-Arm64
```

The published application will be created in the specified `PublishDir` folder defined in each profile, typically under `bin/Release/net8.0/publish/{platform}/`.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Windows.pubxml:9](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/Linux.pubxml:9](), [Software/LogicAnalyzer/LogicAnalyzer/Properties/PublishProfiles/MacOSX-Arm64.pubxml:9]()

## Protocol Decoder Integration

When publishing the application, protocol decoders are automatically included in the output directory:

```mermaid
graph TD
    Build["Build Process"] --> Publish["dotnet publish"]
    Publish --> CopyDecoders["CopyDecoders Target"]
    CopyDecoders --> PublishDir["Published Application<br>with decoders/ folder"]
```

The `CopyDecoders` target is defined in the project file and runs after publishing to copy the decoder files to the output directory.

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:65-70]()

## Building for Development

When building for development purposes:

1. Build in Debug configuration for enhanced debugging information
2. The Avalonia.Diagnostics package is automatically included in Debug builds for UI inspection
3. Debug builds enable additional logging that may be helpful during development

```
# Build in Debug configuration
dotnet build -c Debug
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:34]()

## Common Build Issues and Solutions

### Python Integration

The application uses PythonNet for protocol decoder functionality. Ensure Python 3.8+ is installed and accessible in your PATH.

Source: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:40]()

### Cross-Platform Considerations

- Windows: No special considerations needed
- Linux: Ensure Avalonia dependencies are installed (GTK3)
- macOS: No special considerations for building, though code signing may be required for distribution

### Excluded Files

Some files are deliberately excluded from the build to avoid conflicts:

```
- .gitignore
- FontAwesome assets (handled through AvaloniaResource)
- SampleModes.cs (removed from compilation)
```

Sources: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:13-20](), [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:57-58]()

## Version Information

The application version is defined in the project file and displayed in the About dialog. When building a custom version, you may want to modify this version number.

Source: [Software/LogicAnalyzer/LogicAnalyzer/LogicAnalyzer.csproj:11](), [Software/LogicAnalyzer/LogicAnalyzer/Dialogs/AboutDialog.axaml.cs:15]()

---

# Page: Building the Firmware

# Building the Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Firmware/LogicAnalyzer/.vscode/launch.json](Firmware/LogicAnalyzer/.vscode/launch.json)
- [Firmware/LogicAnalyzer/.vscode/settings.json](Firmware/LogicAnalyzer/.vscode/settings.json)
- [Firmware/LogicAnalyzer/.vscode/targets.log](Firmware/LogicAnalyzer/.vscode/targets.log)
- [Firmware/LogicAnalyzer/CMakeLists.txt](Firmware/LogicAnalyzer/CMakeLists.txt)
- [Firmware/LogicAnalyzer/LogicAnalyzer.c](Firmware/LogicAnalyzer/LogicAnalyzer.c)
- [Firmware/LogicAnalyzer/LogicAnalyzer.pio](Firmware/LogicAnalyzer/LogicAnalyzer.pio)
- [Firmware/LogicAnalyzer/LogicAnalyzer_Structs.h](Firmware/LogicAnalyzer/LogicAnalyzer_Structs.h)
- [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.c](Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.c)
- [Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.h](Firmware/LogicAnalyzer/LogicAnalyzer_WiFi.h)
- [Firmware/LogicAnalyzer_V2/CMakeLists.txt](Firmware/LogicAnalyzer_V2/CMakeLists.txt)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake)
- [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c](Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c)
- [Software/LogicAnalyzer/SharedDriver/CaptureModes.cs](Software/LogicAnalyzer/SharedDriver/CaptureModes.cs)

</details>



This guide explains how to compile and flash the Logic Analyzer firmware to supported hardware targets. The firmware runs on various Raspberry Pi Pico board variants and provides the core functionality for data capture and communication with the desktop application. For information about building the desktop software, see [Building the Software](#5.1).

## Prerequisites

Before building the firmware, you need to set up your development environment with the following components:

```mermaid
flowchart TD
    subgraph "Required Tools"
        SDK["Raspberry Pi Pico SDK"]
        CMake["CMake (3.13+)"]
        Toolchain["ARM GCC Toolchain"]
        Git["Git"]
        Python["Python 3.x"]
    end
    
    subgraph "Optional Tools"
        Picoprobe["Picoprobe/OpenOCD"]
        VSCode["Visual Studio Code + Extensions"]
    end
    
    Developer --> Git
    Git --> Repository["Logic Analyzer Repository"]
    Developer --> SDK
    Developer --> CMake
    Developer --> Toolchain
    Developer --> Python
    Developer -.-> Picoprobe
    Developer -.-> VSCode
    
    Repository --> Firmware["Logic Analyzer Firmware"]
    SDK --> Build["Build Process"]
    CMake --> Build
    Toolchain --> Build
    Python --> Build
    
    Build --> FirmwareBin["Compiled Firmware (.uf2/.elf)"]
    FirmwareBin --> Hardware["Logic Analyzer Hardware"]
```

### Setting Up the Environment

1. **Install the Raspberry Pi Pico SDK**:
   - Follow the official [Raspberry Pi Pico Setup Guide](https://datasheets.raspberrypi.org/pico/getting-started-with-pico.pdf)
   - Set the `PICO_SDK_PATH` environment variable to point to your SDK location

2. **Install the ARM GCC Toolchain**:
   - Install the "GNU Arm Embedded Toolchain"
   - Ensure the toolchain binaries are in your system PATH

3. **Install Build Tools**:
   - CMake (version 3.13 or newer)
   - Build tools (Make or Ninja)
   - Python 3.x

4. **Clone the Repository**:
   ```bash
   git clone https://github.com/gusmanb/logicanalyzer.git
   cd logicanalyzer
   ```

Sources: [Firmware/LogicAnalyzer_V2/CMakeLists.txt:1-22]()

## Firmware Configuration

The Logic Analyzer firmware can be configured for different board types and operating parameters. The configuration is controlled through the `LogicAnalyzer_Build_Settings.cmake` file.

### Board Selection

The Logic Analyzer firmware supports several board types, each with different capabilities:

```mermaid
flowchart TD
    Settings["LogicAnalyzer_Build_Settings.cmake"] --> BoardType["Board Type Selection"]
    BoardType --> Pico["BOARD_PICO<br>(Standard Pi Pico)"]
    BoardType --> Pico2["BOARD_PICO_2<br>(Pi Pico with more RAM)"]
    BoardType --> PicoW["BOARD_PICO_W<br>(Pi Pico W without WiFi)"]
    BoardType --> PicoWWiFi["BOARD_PICO_W_WIFI<br>(Pi Pico W with WiFi)"]
    BoardType --> Zero["BOARD_ZERO<br>(Custom board)"]
    
    Settings --> Options["Build Options"]
    Options --> TurboMode["TURBO_MODE<br>(200MHz overclock)"]
    Options --> DebugBuild["DEBUG_BUILD<br>(Debug symbols)"]
    
    BoardType --> BoardSettings["LogicAnalyzer_Board_Settings.h"]
    BoardSettings --> PicoSettings["Pico Settings:<br>- Max frequency: 100/200MHz<br>- Buffer size: 128KB<br>- 24 channels"]
    BoardSettings --> Pico2Settings["Pico 2 Settings:<br>- Max frequency: 100/200MHz<br>- Buffer size: 384KB<br>- 24 channels"]
    BoardSettings --> PicoWSettings["Pico W Settings:<br>- Max frequency: 100MHz<br>- Buffer size: 128KB<br>- 24 channels"]
    BoardSettings --> ZeroSettings["Zero Settings:<br>- Max frequency: 100/200MHz<br>- Buffer size: 128KB<br>- 24 channels"]
```

To select the board type, edit the `LogicAnalyzer_Build_Settings.cmake` file and set the `BOARD_TYPE` variable:

```cmake
# This file controls the build settings, set your board version
# Current versions: "BOARD_PICO", "BOARD_PICO_W", "BOARD_PICO_W_WIFI", "BOARD_ZERO", "BOARD_PICO_2"
set(BOARD_TYPE "BOARD_PICO_2")
```

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:1-4](), [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:42-131]()

### Build Options

In addition to board selection, you can configure other build options:

1. **TURBO_MODE**: Enables extreme overclocking to 200MHz (not available for Pico W)
   ```cmake
   # Set to 1 to enable 200Mhz mode (warning! extreme overclock and overvoltage!)
   # Not available for the Pico W
   set(TURBO_MODE 1)
   ```

2. **DEBUG_BUILD**: Enables debug symbols and information
   ```cmake
   # Uncomment to be able to debug the build
   # set(DEBUG_BUILD 1)
   ```

Note that enabling TURBO_MODE will overclock and overvoltage the Pico, which may affect its stability and lifespan.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Build_Settings.cmake:5-10](), [Firmware/LogicAnalyzer_V2/CMakeLists.txt:46-49]()

## Building the Firmware

Once you've configured the build settings, you can build the firmware using CMake.

```mermaid
flowchart TD
    CMakeLists["CMakeLists.txt"] --> Build["CMake Build Process"]
    BuildSettings["LogicAnalyzer_Build_Settings.cmake"] --> BoardCheck
    
    subgraph "Build Process"
        BoardCheck["Check Board Type"] --> PicoCheck
        PicoCheck{"Pico W?"} -- Yes --> SetPicoW["Set PICO_BOARD=pico_w"]
        PicoCheck -- No --> SetPico["Set PICO_BOARD=pico"]
        
        SetPicoW --> TurboCheck
        SetPico --> TurboCheck
        TurboCheck{"TURBO_MODE?"} -- Yes --> AddTurboFlag["Add TURBO_MODE define"]
        TurboCheck -- No --> SkipTurbo["Skip turbo settings"]
        
        AddTurboFlag --> DebugCheck
        SkipTurbo --> DebugCheck
        DebugCheck{"DEBUG_BUILD?"} -- Yes --> SetDebug["Keep debug symbols"]
        DebugCheck -- No --> SetRelease["Set Release build for RAM-only"]
        
        SetDebug --> InitSDK
        SetRelease --> InitSDK
        InitSDK["Initialize Pico SDK"] --> CompileSources["Compile source files"]
        CompileSources --> LinkLibraries["Link against libraries"]
        LinkLibraries --> GenerateOutputs["Generate UF2/ELF/BIN"]
    end
    
    Build --> Outputs["Build Outputs:<br>- LogicAnalyzer.uf2<br>- LogicAnalyzer.elf<br>- LogicAnalyzer.bin"]
```

### Building with CMake

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure the build:
   ```bash
   cmake ..
   ```

3. Build the firmware:
   ```bash
   make
   ```

4. After a successful build, you'll find the following files in the build directory:
   - `LogicAnalyzer.uf2` - For direct flashing via USB bootloader
   - `LogicAnalyzer.elf` - For debugging or flashing via SWD
   - `LogicAnalyzer.bin` - Raw binary file

Sources: [Firmware/LogicAnalyzer_V2/CMakeLists.txt:26-49](), [Firmware/LogicAnalyzer_V2/CMakeLists.txt:69-136]()

## Flashing the Firmware

There are two main methods to flash the compiled firmware to your Raspberry Pi Pico board:

### Method 1: UF2 Bootloader (Easiest)

1. Hold the BOOTSEL button on the Pico while connecting it to your computer via USB
2. The Pico will appear as a USB mass storage device
3. Copy the `LogicAnalyzer.uf2` file to the Pico drive
4. The Pico will automatically reboot and run the firmware

### Method 2: Using Picoprobe/OpenOCD (For Debugging)

If you have a Picoprobe or other SWD debugger:

1. Connect the debugger to the SWD pins of your Pico
2. Use OpenOCD to flash the `.elf` file:
   ```bash
   openocd -f interface/picoprobe.cfg -f target/rp2040.cfg -c "program LogicAnalyzer.elf verify reset exit"
   ```

The repository includes VS Code launch configurations for debugging:

```json
{
  "name": "Cortex Debug",
  "executable": "${command:cmake.launchTargetPath}",
  "request": "launch",
  "type": "cortex-debug",
  "servertype": "openocd",
  "device": "RP2040",
  "configFiles": [
    "interface/cmsis-dap.cfg",
    "target/rp2040.cfg"
  ]
}
```

Sources: [Firmware/LogicAnalyzer/.vscode/launch.json:7-30]()

## RAM-Only Execution

For the best timing precision, the firmware can be configured to run entirely from RAM (not flash memory). This is automatically enabled for release builds on BOARD_PICO, BOARD_ZERO, and BOARD_PICO_2 variants.

```cmake
if(NOT DEBUG_BUILD)
    if((BOARD_TYPE STREQUAL "BOARD_PICO") OR (BOARD_TYPE STREQUAL "BOARD_ZERO") OR (BOARD_TYPE STREQUAL "BOARD_PICO_2"))
        message(STATUS "Setting RAM-only compilation")
        pico_set_binary_type(LogicAnalyzer copy_to_ram)
    endif()
endif()
```

This setting allows the firmware to achieve higher sample rates and more precise timing, especially when using the complex trigger modes.

Sources: [Firmware/LogicAnalyzer_V2/CMakeLists.txt:72-78]()

## Firmware Components

The built firmware includes several key components that enable the logic analyzer functionality:

```mermaid
flowchart TD
    Main["LogicAnalyzer.c<br>(Main Application)"] --> Capture["LogicAnalyzer_Capture.c<br>(Data Acquisition)"]
    Main --> PIOPrograms["LogicAnalyzer.pio<br>(PIO State Machine Programs)"]
    Main --> BoardSettings["LogicAnalyzer_Board_Settings.h<br>(Hardware Configuration)"]
    
    Capture --> TriggerTypes["Trigger Types"]
    TriggerTypes --> SimpleTrigger["Simple Edge Trigger"]
    TriggerTypes --> ComplexTrigger["Complex Pattern Trigger"]
    TriggerTypes --> FastTrigger["Fast Pattern Trigger"]
    TriggerTypes --> BlastCapture["Blast Capture<br>(Maximum Speed)"]
    
    PIOPrograms --> CapturePrograms["Capture Programs"]
    CapturePrograms --> PositiveCapture["POSITIVE_CAPTURE"]
    CapturePrograms --> NegativeCapture["NEGATIVE_CAPTURE"]
    CapturePrograms --> ComplexCaptureProgram["COMPLEX_CAPTURE"]
    CapturePrograms --> FastCaptureProgram["FAST_CAPTURE"]
    CapturePrograms --> BlastCaptureProgram["BLAST_CAPTURE"]
    
    BoardSettings --> BoardParameters["Board Parameters"]
    BoardParameters --> MaxFreq["MAX_FREQ"]
    BoardParameters --> BufferSize["CAPTURE_BUFFER_SIZE"]
    BoardParameters --> MaxChannels["MAX_CHANNELS"]
    
    ConfigFile["LogicAnalyzer_Build_Settings.cmake"] --> BoardType["BOARD_TYPE"]
    BoardType --> BoardSettings
```

The firmware is built around Programmable I/O (PIO) state machines that handle high-speed data capture, with different programs for various trigger modes.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Capture.c:15-467](), [Firmware/LogicAnalyzer/LogicAnalyzer.pio:1-205]()

## Troubleshooting

### Common Build Issues

1. **Missing Pico SDK**: If you see errors about missing Pico SDK files, ensure the `PICO_SDK_PATH` environment variable is correctly set.

2. **Toolchain Issues**: Make sure the ARM GCC toolchain is properly installed and in your PATH.

3. **Board Compatibility**: If you're using the Pico W with TURBO_MODE enabled, the build will fail as this combination is not supported:
   ```
   if(TURBO_MODE)
       message(FATAL_ERROR "Cannot enable turbo mode for the Pico W")
   endif()
   ```

4. **Compilation Errors**: If you get compilation errors, try cleaning the build directory and rebuilding:
   ```bash
   rm -rf build/*
   cmake ..
   make
   ```

Sources: [Firmware/LogicAnalyzer_V2/CMakeLists.txt:35-38]()

## Performance Considerations

Different board types and build options affect the performance capabilities of the Logic Analyzer:

| Board Type | TURBO_MODE | Max Sample Rate | Buffer Size | WiFi Support |
|------------|------------|-----------------|-------------|--------------|
| BOARD_PICO | Disabled   | 100 MHz         | 128 KB      | No           |
| BOARD_PICO | Enabled    | 200 MHz         | 128 KB      | No           |
| BOARD_PICO_2 | Disabled | 100 MHz         | 384 KB      | No           |
| BOARD_PICO_2 | Enabled  | 200 MHz         | 384 KB      | No           |
| BOARD_PICO_W | N/A      | 100 MHz         | 128 KB      | Optional     |
| BOARD_ZERO | Disabled   | 100 MHz         | 128 KB      | No           |
| BOARD_ZERO | Enabled    | 200 MHz         | 128 KB      | No           |

Note that enabling TURBO_MODE increases performance but may reduce the stability and longevity of your Pico. The Pico W variant cannot use TURBO_MODE due to hardware limitations.

Sources: [Firmware/LogicAnalyzer_V2/LogicAnalyzer_Board_Settings.h:52-81](), [Firmware/LogicAnalyzer_V2/CMakeLists.txt:35-38]()