<!-- source: DeepWiki mcp.deepwiki.com · repo gusmanb/logicanalyzer · page 1 Logic Analyzer Overview · fetched 2026-11-16 -->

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

