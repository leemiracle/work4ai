<!-- source: DeepWiki mcp.deepwiki.com · repo gusmanb/logicanalyzer · page 3 Firmware Architecture · fetched 2026-11-16 -->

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

