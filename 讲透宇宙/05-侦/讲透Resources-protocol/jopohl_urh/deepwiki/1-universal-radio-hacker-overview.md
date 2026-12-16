<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 1 Universal Radio Hacker Overview · fetched 2026-11-16 -->

# Universal Radio Hacker Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [data/make_manylinux_wheels.sh](data/make_manylinux_wheels.sh)
- [data/manylinux.Dockerfile](data/manylinux.Dockerfile)
- [data/ui/options.ui](data/ui/options.ui)
- [src/urh/cli/urh_cli.py](src/urh/cli/urh_cli.py)
- [src/urh/controller/dialogs/OptionsDialog.py](src/urh/controller/dialogs/OptionsDialog.py)
- [src/urh/dev/PCAPNG.py](src/urh/dev/PCAPNG.py)
- [src/urh/dev/native/SoundCard.py](src/urh/dev/native/SoundCard.py)
- [src/urh/main.py](src/urh/main.py)
- [src/urh/models/FuzzingTableModel.py](src/urh/models/FuzzingTableModel.py)
- [src/urh/ui/views/FuzzingTableView.py](src/urh/ui/views/FuzzingTableView.py)
- [src/urh/ui/views/TableView.py](src/urh/ui/views/TableView.py)
- [src/urh/util/util.py](src/urh/util/util.py)
- [tests/cli/test_cli_logic.py](tests/cli/test_cli_logic.py)
- [tests/cli/test_cli_parsing.py](tests/cli/test_cli_parsing.py)
- [tests/data/TestProjectForCLI.xml](tests/data/TestProjectForCLI.xml)
- [tests/device/TestSoundCard.py](tests/device/TestSoundCard.py)
- [tests/test_util.py](tests/test_util.py)

</details>



The Universal Radio Hacker (URH) is a comprehensive software suite designed for investigating, analyzing, and manipulating wireless protocols. This document provides an overview of URH's purpose, architecture, and core components.

For detailed installation instructions, see the [Installation Guide](#1.1). For command-line usage information, see the [Command Line Interface](#1.2).

## Purpose and Scope

URH enables wireless protocol investigation through a complete workflow:

- **Signal reception** from various Software Defined Radios (SDRs)
- **Demodulation** of signals with automatic detection of modulation parameters
- **Protocol analysis** with manual or automatic field inference
- **Custom encodings** to handle sophisticated data transformations
- **Signal generation** for creating and sending custom messages
- **Protocol fuzzing** for stateless protocol testing
- **Protocol simulation** for stateful protocol analysis and exploitation

URH serves a diverse audience including security researchers, wireless engineers, and hobbyists interested in understanding and working with radio signals and protocols.

Sources: [README.md:11-15]()

## System Architecture

URH follows a Model-View-Controller architecture with a modular design that separates the user interface, signal processing logic, and device interfaces.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core Application"
        MainController["MainController"]
        ProjectManager["ProjectManager"]
        PluginManager["PluginManager"]
        BackendHandler["BackendHandler"]
        
        MainController --> ProjectManager
        MainController --> PluginManager
        MainController --> BackendHandler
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
        Modulator["Modulator"]
        Encoding["Encoding"]
        
        SignalTabController --> Signal
        Signal --> ProtocolAnalyzer
        CompareFrameController --> ProtocolAnalyzer
        GeneratorTabController --> Modulator
    end
    
    subgraph "Device Interfaces"
        VirtualDevice["VirtualDevice"]
        Device["Native Device"]
        NetworkSDRInterface["NetworkSDRInterface"]
        
        BackendHandler --> VirtualDevice
        VirtualDevice --> Device
        VirtualDevice --> NetworkSDRInterface
    end
```

Sources: [README.md](), [src/urh/main.py:122-183]()

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Input Sources"
        SDR["SDR Hardware"]
        Files["Signal Files"]
        Network["Network Socket"]
    end
    
    subgraph "Data Processing"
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
    
    SDR --> |"IQ Samples"| VirtualDevice
    Files --> |"Load"| Signal
    Network --> |"IQ Samples"| NetworkSDRInterface
    
    VirtualDevice --> |"IQ Data"| Signal
    Signal --> |"Raw Signal"| Demodulation
    Demodulation --> |"Bits"| ProtocolAnalyzer
    ProtocolAnalyzer --> |"Messages"| FieldExtraction
    FieldExtraction --> |"Labeled Fields"| MessageType
    
    MessageType --> |"Structure"| ProtocolLabels
    ProtocolLabels --> |"Variations"| Fuzzing
    
    MessageType --> |"Encode"| Modulator
    Modulator --> |"IQ Samples"| GeneratedSignal
    ProtocolAnalyzer --> |"Export"| PCAPNG
    MessageType --> |"Configure"| Simulation
    Simulation --> |"Send via"| VirtualDevice
    GeneratedSignal --> |"Send via"| VirtualDevice
    VirtualDevice --> SDR
```

Sources: [src/urh/dev/PCAPNG.py](), [tests/test_util.py:89-116]()

## Key Components

### Main Controllers

The URH application is structured around several key controllers that manage different aspects of the workflow:

| Controller | Purpose |
|------------|---------|
| MainController | Central orchestrator that coordinates all aspects of the application |
| SignalTabController | Manages signal recording, loading, and interpretation |
| CompareFrameController | Handles protocol analysis, message comparison, and labeling |
| GeneratorTabController | Controls message creation and signal generation |
| SimulatorTabController | Manages protocol simulation for stateful testing |

Sources: [src/urh/main.py:182-183]()

### Device Abstraction Layer

URH implements a flexible device abstraction layer that allows it to support multiple SDR hardware types through a consistent interface.

```mermaid
classDiagram
    class Device {
        +DATA_TYPE
        +DEVICE_LIB
        +Command enum
        +setup_device()
        +shutdown_device()
        +device_receive()
        +device_send()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class VirtualDevice {
        +Mode enum
        +backend
        +start()
        +stop()
        +samples_to_send
        +frequency
        +sample_rate
        +gain
    }
    
    class BackendHandler {
        +gnuradio_is_installed
        +device_backends
        +get_backends()
        +set_selected_backend()
    }
    
    Device <|-- HackRF
    Device <|-- RTLSDR
    Device <|-- LimeSDR
    Device <|-- AirSpy
    Device <|-- SoundCard
    
    VirtualDevice --> BackendHandler
    VirtualDevice --> Device
    VirtualDevice --> NetworkSDRInterfacePlugin
```

Sources: [src/urh/dev/native/SoundCard.py:12-143](), [src/urh/controller/dialogs/OptionsDialog.py:43-144]()

### Supported SDR Hardware

URH provides native and GNU Radio backends for various SDR devices:

| Device | Native Support | GNU Radio Support | Audio I/O |
|--------|---------------|-------------------|-----------|
| HackRF | Yes | Yes | No |
| RTL-SDR | Yes | Yes | No |
| LimeSDR | Yes | Yes | No |
| USRP | Yes | Yes | No |
| BladeRF | Yes | Yes | No |
| Airspy | Yes | Yes | No |
| SDRplay | Yes | Yes | No |
| PlutoSDR | Yes | Yes | No |
| SoundCard | Yes | No | Yes |

Sources: [tests/test_util.py:151-186](), [src/urh/dev/native/SoundCard.py]()

## Installation and Setup

URH runs on Windows, Linux, and macOS. Installation methods vary by platform:

### Windows
- Use the [installer](https://github.com/jopohl/urh/releases) - no additional dependencies required
- Requires Windows with KB2999226 installed if you encounter runtime errors

### Linux
- Install with pipx (recommended): `pipx install urh`
- Or use your distribution's package manager (Arch, Gentoo, Fedora, openSUSE, etc.)
- Docker images available at jopohl/urh

### macOS
- Use the DMG installer (recommended for macOS 13+)
- Or install with Homebrew: `brew install urh`

### Running from Source
```bash
git clone https://github.com/jopohl/urh/
cd urh/src/urh
./main.py
```

Sources: [README.md:48-106](), [.github/workflows/ci.yml:1-197]()

## Basic Workflow

URH organizes the protocol investigation workflow into four main tabs:

1. **Interpretation Tab**: Record or load signals, apply demodulation to extract bits
2. **Analysis Tab**: Group and analyze demodulated messages, identify protocol structure
3. **Generator Tab**: Create custom messages based on the analyzed protocol
4. **Simulator Tab**: Set up and run simulations for stateful protocols

### Interpretation Phase
This phase focuses on converting raw RF signals into bits through:
- Signal loading or recording from SDRs
- Automatic or manual signal parameter detection
- Demodulation and noise filtering
- Synchronization and bit extraction

### Analysis Phase
The analysis phase helps you understand protocol structure through:
- Message grouping and comparison
- Field identification and labeling
- Automatic protocol field inference
- Decoding of specialized encodings

### Generation Phase
After understanding a protocol, you can create custom messages:
- Manual message creation
- Fuzzing to test protocol robustness
- Encoding and modulation to generate signals

### Simulation Phase
For stateful protocols, simulation allows interaction testing:
- State machine creation
- Conditional message sending
- Response analysis and validation

Sources: [README.md:130-137]()

## Configuration Options

URH provides extensive configuration through its Options dialog:

| Category | Options |
|----------|---------|
| View | Default view format (Bit/Hex/ASCII), Theme, Font size |
| Device | Enable/disable devices, Backend selection |
| Generation | Modulation accuracy, Fuzzing settings |
| Plugins | Enable/disable plugins |
| Field types | Custom protocol field types |

Sources: [src/urh/controller/dialogs/OptionsDialog.py:172-699](), [data/ui/options.ui]()

## Command Line Interface

URH provides a command-line interface for automated tasks, supporting both signal recording and transmission operations:

```bash
# Record a signal at 433.92 MHz with HackRF
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 -rx

# Transmit a signal
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 -tx -m "10101010"
```

The CLI supports all URH devices and offers extensive options for modulation, demodulation, and signal processing.

Sources: [src/urh/cli/urh_cli.py:64-526](), [tests/cli/test_cli_parsing.py:16-238]()

## Use Cases and Examples

URH has been successfully used for various applications:

- Reverse engineering and controlling restaurant pagers
- Cloning remote controls for various devices
- Analyzing and controlling wireless blinds
- Testing security of wireless keyboards and presenters
- Reverse engineering weather station protocols
- Analyzing and manipulating wireless power sockets

Sources: [README.md:109-124]()

---

