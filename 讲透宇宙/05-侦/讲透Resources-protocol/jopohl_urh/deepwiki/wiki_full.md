# Page: Universal Radio Hacker Overview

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/make_manylinux_wheels.sh](data/make_manylinux_wheels.sh)
- [data/manylinux.Dockerfile](data/manylinux.Dockerfile)
- [setup.py](setup.py)
- [src/urh/dev/native/ExtensionHelper.py](src/urh/dev/native/ExtensionHelper.py)
- [src/urh/dev/native/lib/csdrplay.pxd](src/urh/dev/native/lib/csdrplay.pxd)
- [src/urh/dev/native/lib/sdrplay.pyx](src/urh/dev/native/lib/sdrplay.pyx)
- [tests/__init__.py](tests/__init__.py)

</details>



This guide covers detailed installation instructions for the Universal Radio Hacker (URH) across different operating systems. URH is a comprehensive software suite for investigating unknown wireless protocols with support for many Software Defined Radio (SDR) devices. For usage information after installation, see [Universal Radio Hacker Overview](#1).

## Installation Methods Overview

URH can be installed through multiple methods depending on your operating system and preferences.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        direction TB
        Start["Choose Installation Method"]
        Start --> Windows
        Start --> Linux
        Start --> macOS
        Start --> Source["From Source\n(All platforms)"]
        
        Windows --> WinInstaller["Official Installer (.exe)"]
        
        Linux --> Pipx["pipx install"]
        Linux --> PackageManager["Package Manager\n(Arch, Fedora, etc.)"]
        Linux --> Docker["Docker Image"]
        
        macOS --> DMG["Official DMG"]
        macOS --> Brew["Homebrew"]
        
        Source --> GitClone["Git Clone"]
        GitClone --> RunDirect["Run Directly"]
        GitClone --> InstallFromSource["Install with setup.py"]
    end
```

Sources: [README.md:47-106]()

## System Requirements

- Python 3.4 or newer (Python 3.8+ recommended)
- Required Python packages: NumPy, PyQt5, psutil, Cython
- SDR hardware (optional, but recommended for full functionality)

Sources: [setup.py:5-9](), [setup.py:145-156]()

## Platform-Specific Installation

### Windows

1. **Using the Installer (Recommended)**:
   - Download the latest installer from the [official releases page](https://github.com/jopohl/urh/releases)
   - Run the installer and follow the on-screen instructions
   - No additional dependencies are required as they are included in the installer

If you encounter an error about missing `api-ms-win-crt-runtime-l1-1-0.dll`, run Windows Update or install [KB2999226](https://support.microsoft.com/en-us/help/2999226/update-for-universal-c-runtime-in-windows).

Sources: [README.md:50-53](), [.github/workflows/ci.yml:53-62]()

### Linux

#### Using pipx (Recommended)

[pipx](https://pypa.github.io/pipx/) creates isolated environments for Python applications and is the recommended installation method for URH on Linux:

```bash
pipx install urh
```

This method includes all native extensions precompiled, simplifying the installation process.

#### Using Package Managers

URH is available in repositories of many Linux distributions:

| Distribution | Installation Command |
|--------------|----------------------|
| Arch Linux   | `pacman -S urh`      |
| Fedora       | `dnf install urh`    |
| openSUSE     | `zypper install urh` |
| Gentoo       | `emerge -av urh`     |
| NixOS        | `nix-env -i urh`     |
| FreeBSD      | `pkg install urh`    |

**Note**: For native SDR support when installing via package managers, you must install the appropriate `-dev` packages for your SDRs (e.g., `hackrf-dev`) **before** installing URH.

#### Using Docker

Official Docker image with all native backends included:

```bash
docker pull jopohl/urh
docker run -it jopohl/urh
```

#### SDR Device Access

To access your SDR hardware as a non-root user, you need to install udev rules:

```bash
# Example for HackRF
echo 'ATTR{idVendor}=="1d50", ATTR{idProduct}=="6089", SYMLINK+="hackrf-one-%k", MODE="660", GROUP="plugdev"' | sudo tee /etc/udev/rules.d/52-hackrf.rules
sudo udevadm control --reload-rules
```

Full udev rules for all supported devices are available in the URH wiki.

Sources: [README.md:55-71](), [.github/workflows/ci.yml:64-94]()

### macOS

#### Using DMG (Recommended for macOS 13+)

1. Download the latest DMG file from [releases page](https://github.com/jopohl/urh/releases)
2. Mount the DMG file and drag the URH application to your Applications folder

#### Using Homebrew

```bash
brew install urh
```

Sources: [README.md:73-82](), [.github/workflows/ci.yml:76-92]()

## Building from Source

Building from source allows you to get the latest development version and customize the build process.

### Prerequisites

- Python 3.4+ (3.8+ recommended)
- Setuptools (`python3 -m pip install setuptools`)
- Cython (`python3 -m pip install cython`)
- NumPy (`python3 -m pip install numpy`)
- PyQt5 (`python3 -m pip install pyqt5`)
- C/C++ compiler (gcc/clang on Linux/macOS, MSVC on Windows)
- SDR development libraries (optional, for native device support)

### Running without Installation

To run URH directly from source without installation:

```bash
git clone https://github.com/jopohl/urh/
cd urh/src/urh
./main.py
```

### Installing from Source

```bash
git clone https://github.com/jopohl/urh/
cd urh
python setup.py install
```

After installation, you can run URH by typing `urh` in a terminal.

Sources: [README.md:84-106](), [setup.py:157-182]()

## Native Device Support

URH provides native support for various SDR devices. The build system automatically detects available device libraries during installation.

```mermaid
graph LR
    subgraph "Native Device Support"
        direction TB
        URH["URH Core"]
        
        URH --> DeviceAbstraction["Device Abstraction Layer"]
        
        DeviceAbstraction --> Native["Native Backends"]
        Native --> HackRF["HackRF"]
        Native --> RTL["RTL-SDR"]
        Native --> LimeSDR["LimeSDR"]
        Native --> Airspy["Airspy"]
        Native --> BladeRF["BladeRF"]
        Native --> USRP["USRP"]
        Native --> SDRplay["SDRplay"]
        Native --> PlutoSDR["PlutoSDR"]
        
        DeviceAbstraction --> Network["Network SDR Interface"]
    end
```

### Required Dependencies for Device Support

The following table shows the library dependencies needed for each supported SDR device:

| Device    | Library Name          | Development Package (Linux)  | Homebrew Package (macOS)   |
|-----------|----------------------|----------------------------|---------------------------|
| HackRF    | libhackrf            | libhackrf-dev              | hackrf                   |
| RTL-SDR   | librtlsdr            | librtlsdr-dev              | librtlsdr                |
| LimeSDR   | LimeSuite            | liblimesuite-dev           | limesuite                |
| Airspy    | libairspy            | libairspy-dev              | airspy                   |
| BladeRF   | libbladeRF           | libbladerf-dev             | libbladerf               |
| USRP      | libuhd               | libuhd-dev                 | uhd                      |
| SDRplay   | libmirsdrapi-rsp     | -                          | -                        |
| PlutoSDR  | libiio               | libiio-dev                 | libiio                   |

**Note**: SDRplay requires proprietary drivers available from the [SDRplay website](https://www.sdrplay.com/downloads/).

Sources: [src/urh/dev/native/ExtensionHelper.py:22-56](), [.github/workflows/ci.yml:76-92](), [data/manylinux.Dockerfile:3-53]()

## Verifying the Installation

After installation, you can verify that URH is correctly installed and check which native device backends are available:

```bash
# Run URH
urh

# Check version
urh --version

# Check available device backends (command line)
python -c "from urh.dev.native.ExtensionHelper import perform_health_check; print(perform_health_check())"
```

Expected output if all dependencies are correctly installed:
```
airspy -- OK
bladerf -- OK
hackrf -- OK
limesdr -- OK
plutosdr -- OK
rtlsdr -- OK
sdrplay -- OK
usrp -- OK
```

Sources: [src/urh/dev/native/ExtensionHelper.py:287-296](), [.github/workflows/ci.yml:115-130]()

## Troubleshooting

### Common Issues

1. **Missing SDR device support**: 
   - Ensure you have installed the appropriate device libraries and development packages
   - On Linux, verify udev rules are properly set up for device access

2. **Windows DLL Errors**:
   - Missing `api-ms-win-crt-runtime-l1-1-0.dll`: Install the Universal C Runtime via Windows Update or directly with [KB2999226](https://support.microsoft.com/en-us/help/2999226/update-for-universal-c-runtime-in-windows)

3. **Build Errors**:
   - Make sure you have a compatible C/C++ compiler installed
   - Install Cython with `pip install cython` before attempting to build

4. **Permission Issues (Linux/macOS)**:
   - For device access errors: Add your user to the appropriate group (e.g., `plugdev` for HackRF) or install udev rules
   - For installation errors: Use `sudo` or consider using a virtual environment

5. **macOS Issues**:
   - If using a DMG, ensure you're on macOS 13 or newer
   - For homebrew installations, ensure XCode command line tools are installed with `xcode-select --install`

Sources: [README.md:53](), [README.md:63-68](), [.github/workflows/ci.yml:64-94]()

### Rebuilding Native Extensions

If you need to manually rebuild the native extensions:

```bash
cd path/to/urh
python src/urh/cythonext/build.py
python src/urh/dev/native/ExtensionHelper.py
```

Sources: [.github/workflows/ci.yml:100-101](), [src/urh/dev/native/ExtensionHelper.py:299-340]()

## Command Line Options

For information about using URH from the command line, see [Command Line Interface](#1.2).

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



The Universal Radio Hacker (URH) Command Line Interface provides access to URH's core functionality without using the graphical interface. This enables automation, scripting, and integration with other tools for signal analysis, reception, and transmission tasks.

## Overview

The CLI allows users to configure Software Defined Radio (SDR) devices, receive and decode signals, and transmit custom signals through command-line arguments. It supports various modulation types, encoding schemes, and raw data processing.

```mermaid
flowchart TB
    subgraph "Command Line Interface"
        CLI["Command Parser"]
        BH["Backend Handler"]
        DEV["Device Manager"]
        MOD["Modulator"]
        DEMOD["Demodulator"]
        SNIFF["Protocol Sniffer"]
        ENC["Encoder/Decoder"]
    end
    
    CLI --> BH
    BH --> DEV
    CLI --> MOD
    CLI --> DEMOD
    CLI --> SNIFF
    CLI --> ENC
    
    DEV <--> SDR["SDR Hardware"]
    
    INPUT["User Input\n(Commands)"] --> CLI
    PROJECT["Project Files"] --> CLI
    
    DEV --> RX["Signal Reception"]
    DEV --> TX["Signal Transmission"]
    
    RX --> DEMOD
    DEMOD --> SNIFF
    SNIFF --> OUTPUT["Decoded Messages"]
    
    MESSAGES["Messages to Send"] --> MOD
    MOD --> TX
```

Sources: [src/urh/cli/urh_cli.py:65-213](), [src/urh/main.py:62-207]()

## Basic Usage

The URH CLI is invoked through the main URH executable with appropriate command-line arguments:

```
urh [project_file] [options]
```

At minimum, you must specify:
1. A device (`--device`)
2. Center frequency (`--frequency`)
3. Sample rate (`--sample-rate`)
4. Operation mode (`--receive` or `--transmit`)

### Basic Examples

Receive signals:
```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --receive
```

Transmit a binary message:
```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --transmit --messages "10101010"
```

## Command Line Arguments

The command-line parser is organized into logical groups of related parameters:

```mermaid
graph TD
    subgraph "URH CLI Arguments"
        SDR["Software Defined Radio Settings"]
        MOD["Modulation/Demodulation Settings"]
        DATA["Data Configuration"]
        MISC["Miscellaneous Options"]
    end
    
    SDR --> DEV["--device\n(Select SDR)"]
    SDR --> FREQ["--frequency\n(Center frequency)"]
    SDR --> SR["--sample-rate\n(Sample rate)"]
    SDR --> BW["--bandwidth\n(Optional bandwidth)"]
    SDR --> GAIN["--gain, --if-gain, --baseband-gain\n(Gain settings)"]
    
    MOD --> MT["--modulation-type\n(ASK, FSK, PSK, etc.)"]
    MOD --> CF["--carrier-frequency\n(Carrier frequency)"]
    MOD --> SPS["--samples-per-symbol\n(Symbol length)"]
    MOD --> PARAM["--parameters\n(Modulation parameters)"]
    
    DATA --> MSG["--messages\n(Messages to send)"]
    DATA --> FILE["--filename\n(Input/output file)"]
    DATA --> ENC["--encoding\n(Signal encoding)"]
    DATA --> HEX["--hex\n(Use hex format)"]
    
    MISC --> MODE["--receive / --transmit\n(Operation mode)"]
    MISC --> RAW["--raw\n(Raw IQ data mode)"]
    MISC --> HELP["--help\n(Show help)"]
```

Sources: [src/urh/cli/urh_cli.py:296-513]()

## Operation Modes

### Receive Mode

In receive mode (`--receive` or `-rx`), the CLI configures an SDR to capture signals, processes them through demodulation, and outputs the decoded messages:

```mermaid
flowchart LR
    subgraph "Receive Mode"
        direction LR
        DEV["Device Configuration\n(--device, --frequency, etc.)"]
        SNIFF["Protocol Sniffer"]
        PROC["Signal Processing\n(--center, --noise, etc.)"]
        DEC["Message Decoding\n(--encoding)"]
        OUT["Output\n(Console or File)"]
    end
    
    DEV --> SNIFF
    SNIFF --> PROC
    PROC --> DEC
    DEC --> OUT
```

Sources: [src/urh/cli/urh_cli.py:159-197]()

### Transmit Mode

In transmit mode (`--transmit` or `-tx`), the CLI takes messages, modulates them according to specified parameters, and transmits them using the configured SDR:

```mermaid
flowchart LR
    subgraph "Transmit Mode"
        direction LR
        MSG["Message Input\n(--messages or --filename)"]
        ENC["Message Encoding\n(--encoding)"]
        MOD["Modulation\n(--modulation-type, --parameters)"]
        DEV["Device Configuration\n(--device, --frequency)"]
        TX["Transmission"]
    end
    
    MSG --> ENC
    ENC --> MOD
    MOD --> DEV
    DEV --> TX
```

Sources: [src/urh/cli/urh_cli.py:208-242](), [src/urh/cli/urh_cli.py:245-263]()

## Advanced Usage

### Working with Project Files

You can load settings from an existing URH project file by specifying it as the first argument:

```
urh my_project.xml --receive
```

The project file can provide device settings, modulation parameters, and other configuration options, reducing the need for extensive command-line arguments.

Sources: [src/urh/cli/urh_cli.py:266-293](), [tests/data/TestProjectForCLI.xml:1-33]()

### Message Format

When sending messages (`--messages` or `-m`), you can specify pauses between messages using the `/` separator:

```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --transmit --messages "1010/1s 0101/500ms"
```

This sends "1010" followed by a 1-second pause, then "0101" followed by a 500ms pause.

Time units supported:
- `s` (seconds)
- `ms` (milliseconds)
- `µs` (microseconds)
- `ns` (nanoseconds)

If no unit is specified, the pause is in samples.

Sources: [src/urh/cli/urh_cli.py:208-242](), [tests/cli/test_cli_parsing.py:177-209]()

### Signal Encoding

The CLI supports custom signal encodings through the `--encoding` parameter:

```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --encoding "Invert,Differential Encoding" --receive
```

Multiple encodings can be chained by separating them with commas.

Sources: [src/urh/cli/urh_cli.py:200-205](), [tests/cli/test_cli_parsing.py:151-156]()

## Parameter Reference Table

| Parameter Group | Parameter | Description | Example |
|----------------|-----------|-------------|---------|
| **SDR Settings** | `--device` | SDR device type | `--device HackRF` |
| | `--frequency` | Center frequency in Hz | `--frequency 433.92e6` |
| | `--sample-rate` | Sample rate in Hz | `--sample-rate 2e6` |
| | `--bandwidth` | Bandwidth in Hz (defaults to sample rate) | `--bandwidth 1e6` |
| | `--gain` | RF gain setting | `--gain 20` |
| | `--if-gain` | IF gain setting | `--if-gain 40` |
| | `--baseband-gain` | Baseband gain setting | `--baseband-gain 30` |
| | `--device-identifier` | Serial number or index | `--device-identifier 0` |
| **Modulation** | `--modulation-type` | Type of modulation | `--modulation-type FSK` |
| | `--carrier-frequency` | Carrier frequency in Hz | `--carrier-frequency 10000` |
| | `--samples-per-symbol` | Samples per symbol | `--samples-per-symbol 100` |
| | `--parameters` | Modulation parameters | `--parameters 20e3 -20e3` |
| **Demodulation** | `--center` | Center for demodulation | `--center 0.5` |
| | `--noise` | Noise threshold | `--noise 0.1` |
| | `--tolerance` | Demodulation tolerance | `--tolerance 5` |
| **Data** | `--messages` | Messages to send | `--messages "1010/1s 0101"` |
| | `--filename` | Input/output file | `--filename data.txt` |
| | `--encoding` | Signal encoding | `--encoding "Invert"` |
| | `--hex` | Use hex format | `--hex` |
| **Mode** | `--receive` or `-rx` | Receive mode | `--receive` |
| | `--transmit` or `-tx` | Transmit mode | `--transmit` |
| | `--raw` | Raw IQ data mode | `--raw` |

Sources: [src/urh/cli/urh_cli.py:296-513]()

## Usage Examples

### Basic Signal Reception

```
urh --device RTL-SDR --frequency 433.92e6 --sample-rate 2e6 --receive --receive-time 10
```

This command configures an RTL-SDR to receive at 433.92 MHz with a sample rate of 2 MHz for 10 seconds.

### Basic Signal Transmission

```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --transmit --messages "10101010/1s 11001100/500ms"
```

This transmits two messages with pauses in between using a HackRF.

### Using Modulation Parameters

```
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --transmit --modulation-type FSK --parameters 20e3 -20e3 --samples-per-symbol 100 --messages "10101010"
```

This transmits a binary FSK-modulated signal with a frequency shift of ±20 kHz.

### Receiving with Custom Demodulation Settings

```
urh --device RTL-SDR --frequency 433.92e6 --sample-rate 2e6 --receive --center 0.5 --noise 0.1 --tolerance 10 --modulation-type ASK
```

This configures custom demodulation parameters for receiving an ASK-modulated signal.

### Using a Project File

```
urh my_project.xml --receive
```

This loads device and modulation settings from the project file and starts reception.

Sources: [tests/cli/test_cli_parsing.py:17-209](), [tests/cli/test_cli_logic.py:11-36]()

## Integration with Scripts

The CLI can be easily integrated with shell scripts or other programming languages:

```bash
#!/bin/bash
# Example script to capture and process signals

# Capture a signal
urh --device RTL-SDR --frequency 433.92e6 --sample-rate 2e6 --receive --filename captured.txt --receive-time 10

# Process and retransmit
urh --device HackRF --frequency 433.92e6 --sample-rate 2e6 --transmit --filename captured.txt
```

This provides powerful automation capabilities for signal intelligence and testing applications.

## Limitations

- The CLI does not provide the full interactive analysis capabilities of the GUI
- Some advanced features like protocol analysis and automatic field detection are limited in the CLI
- Visual aids for signal interpretation are not available in CLI mode

For more advanced signal analysis functions, consider using the full URH graphical interface as described in [Universal Radio Hacker Overview](#1).

---

# Page: System Architecture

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

# Page: Core Controllers

# Core Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/CompareFrameController.py](src/urh/controller/CompareFrameController.py)
- [src/urh/controller/GeneratorTabController.py](src/urh/controller/GeneratorTabController.py)
- [src/urh/controller/MainController.py](src/urh/controller/MainController.py)
- [src/urh/signalprocessing/Modulator.py](src/urh/signalprocessing/Modulator.py)
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py](src/urh/signalprocessing/ProtocolAnalyzerContainer.py)
- [src/urh/ui/ui_main.py](src/urh/ui/ui_main.py)

</details>



The Core Controllers in Universal Radio Hacker (URH) form the backbone of the application, orchestrating the various components and handling user interactions. This page explains the main controller hierarchy, how controllers coordinate functionality across URH's modules, and the relationships between them.

For information about device interfaces and hardware abstraction, see [Device Abstraction Layer](#3).

## Controller Hierarchy

URH follows a hierarchical controller structure with the `MainController` at the top level, coordinating several specialized tab controllers that manage different aspects of the application.

```mermaid
graph TD
    subgraph "Main Controller"
        MC["MainController"]
        UG["UndoGroup"]
    end
    
    subgraph "Tab Controllers"
        STC["SignalTabController"]
        CFC["CompareFrameController"]
        GTC["GeneratorTabController"]
        SIMTC["SimulatorTabController"]
    end
    
    subgraph "Project Management"
        PM["ProjectManager"]
        PLM["ParticipantLegendModel"]
    end
    
    subgraph "Plugin System"
        PLUG["PluginManager"]
    end
    
    MC --> STC
    MC --> CFC
    MC --> GTC
    MC --> SIMTC
    MC --> PM
    MC --> PLUG
    MC --> UG
    MC --> PLM
    
    UG --> STC
    UG --> CFC
    UG --> GTC
    
    STC -.-> CFC
    CFC -.-> GTC
    GTC -.-> SIMTC
```

Sources: [src/urh/controller/MainController.py:57-81](). [src/urh/controller/MainController.py:136-139]()

## MainController

The `MainController` is the primary orchestrator that initializes all other controllers and manages application-wide functionality. It sets up the UI, creates connections between controllers, and handles file and project operations.

### Initialization Process

The `MainController` initialization creates and configures all other controllers, establishes the undo/redo framework, and sets up the file tree and main UI components.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MC as "MainController"
    participant STC as "SignalTabController"
    participant CFC as "CompareFrameController" 
    participant GTC as "GeneratorTabController"
    participant SIMTC as "SimulatorTabController"
    participant PM as "ProjectManager"
    participant PLUG as "PluginManager"
    
    App->>MC: Initialize
    MC->>PM: Create ProjectManager
    MC->>PLUG: Create PluginManager
    MC->>STC: Create SignalTabController(project_manager)
    MC->>CFC: Create CompareFrameController(plugin_manager, project_manager)
    MC->>GTC: Create GeneratorTabController(compare_frame_controller, project_manager)
    MC->>SIMTC: Create SimulatorTabController(compare_frame_controller, generator_tab_controller, project_manager)
    
    MC->>MC: create_connects()
    MC->>MC: Setup UndoGroup
    MC->>MC: Setup file system model
    MC->>MC: refresh_main_menu()
    MC->>MC: apply_default_view()
```

Sources: [src/urh/controller/MainController.py:44-195]()

### Key Properties and Methods

The `MainController` provides these critical functions:

| Function | Description |
|----------|-------------|
| `add_signalfile()` | Adds a signal file to the application (IQ data) |
| `add_protocol_file()` | Adds a protocol file to the application |
| `add_files()` | Handles various file types and routes to appropriate handlers |
| `close_all_files()` | Closes all open signals and protocols |
| `save_project()` | Saves the current project state |
| `show_options_dialog_specific_tab()` | Shows different settings tabs |
| `show_project_settings()` | Shows project configuration options |

Sources: [src/urh/controller/MainController.py:394-421](), [src/urh/controller/MainController.py:506-575](), [src/urh/controller/MainController.py:637-640]()

## Tab Controllers

URH implements four main tab controllers that handle specific aspects of signal processing, analysis, and simulation.

### SignalTabController

Manages the Interpretation tab where signals are loaded, visualized, and preprocessed. It handles signal frames and coordinates with the `CompareFrameController` for protocol analysis.

Key responsibilities:
- Signal visualization and interpretation
- Signal demodulation configuration
- Signal filtering and preprocessing
- Managing multiple signal frames

### CompareFrameController

Manages the Analysis tab for protocol interpretation and analysis. This controller processes demodulated binary data, organizes it into messages, and allows pattern analysis.

```mermaid
graph TD
    CFC["CompareFrameController"]
    
    subgraph "Models"
        PTM["ProtocolTableModel"]
        PTTM["ProtocolTreeModel"]
        MTTM["MessageTypeTableModel"]
        LVM["LabelValueTableModel"]
        PLM["ParticipantListModel"]
    end
    
    subgraph "Protocol Processing"
        PA["ProtocolAnalyzer"] 
        MT["MessageTypes"]
        PG["ProtocolGroups"]
    end
    
    subgraph "UI Elements"
        TVP["tblViewProtocol"]
        TVL["tblLabelValues"]
        TVMT["tblViewMessageTypes"]
        TVT["treeViewProtocols"]
    end
    
    CFC --> PTM
    CFC --> PTTM
    CFC --> MTTM
    CFC --> LVM
    CFC --> PLM
    
    PTM --> PA
    PTTM --> PG
    MTTM --> MT
    
    PTM --> TVP
    LVM --> TVL
    MTTM --> TVMT
    PTTM --> TVT
    
    TVP -.-> CFC
    TVL -.-> CFC
    TVMT -.-> CFC
    TVT -.-> CFC
```

Key responsibilities:
- Managing protocol messages and their decodings
- Message type and protocol label management
- Protocol group organization
- Protocol comparison and analysis
- Protocol import/export

The `CompareFrameController` uses several models to organize and present protocol data:
- `ProtocolTableModel`: For the main message table
- `ProtocolTreeModel`: For the protocol group tree
- `MessageTypeTableModel`: For message type management
- `LabelValueTableModel`: For protocol field/label values

Sources: [src/urh/controller/CompareFrameController.py:55-66](), [src/urh/controller/CompareFrameController.py:131-146]()

### GeneratorTabController

Manages the Generator tab for creating and sending custom protocol messages. It handles signal generation, modulation, and fuzzing.

```mermaid
graph TD
    GTC["GeneratorTabController"]
    
    subgraph "Models"
        GTM["GeneratorTableModel"]
        GTRM["GeneratorTreeModel"]
        GLM["GeneratorListModel"]
    end
    
    subgraph "Signal Generation"
        MOD["Modulators"]
        PAC["ProtocolAnalyzerContainer"]
        FUZZ["Fuzzing"]
    end
    
    subgraph "Plugins"
        NSDR["NetworkSDRInterface"]
        RFCAT["RfCatPlugin"]
        FZ["FlipperZeroSubPlugin"]
    end
    
    GTC --> GTM
    GTC --> GTRM
    GTC --> GLM
    
    GTC --> MOD
    GTM --> PAC
    GTC --> FUZZ
    
    GTC --> NSDR
    GTC --> RFCAT
    GTC --> FZ
    
    GTRM -.-> CFC["CompareFrameController"]
```

Key responsibilities:
- Creating and modifying protocol messages
- Managing modulation profiles
- Fuzzing protocol fields
- Generating signals for transmission
- Interfacing with transmission plugins

Sources: [src/urh/controller/GeneratorTabController.py:39-81](), [src/urh/controller/GeneratorTabController.py:136-219]()

### SimulatorTabController

Manages the Simulator tab for creating and running interactive protocol simulations. It allows creating message exchange scenarios and testing device responses.

Key responsibilities:
- Simulation configuration
- Message flow definition
- Runtime simulation execution
- Conditional message paths
- Simulation logging and analysis

## Controller Communication and Data Flow

Controllers in URH communicate primarily through signals and slots (using PyQt's signal mechanism) and by directly accessing each other's methods when appropriate.

```mermaid
sequenceDiagram
    participant MC as "MainController"
    participant STC as "SignalTabController"
    participant CFC as "CompareFrameController"
    participant GTC as "GeneratorTabController"
    participant SIMTC as "SimulatorTabController"
    
    Note over MC,SIMTC: Signal Creation Flow
    STC->>CFC: signal_created(signal, protocol)
    CFC->>CFC: add_protocol(protocol)
    
    Note over MC,SIMTC: Protocol Analysis Flow
    CFC->>STC: show_interpretation_clicked(msg_index)
    STC->>STC: show_protocol_selection(msg_index)
    
    Note over MC,SIMTC: Generator Data Flow 
    CFC->>GTC: protocol_updated
    GTC->>GTC: refresh_tree()
    
    Note over MC,SIMTC: Project Update Flow
    MC->>STC: project_updated
    MC->>CFC: project_updated
    MC->>GTC: project_updated
    MC->>SIMTC: project_updated
```

### Key Connection Points

The `MainController` establishes connections between controllers in the `create_connects()` method, connecting signals from one controller to slots in another.

Important connections include:
1. Signal tab signals to Compare frame slots (for protocol handling)
2. Compare frame signals to Signal tab slots (for interpretation navigation)
3. Generator tab connections to Compare frame (for protocol updates)
4. Project manager signals to all controllers (for project state updates)

Sources: [src/urh/controller/MainController.py:204-362](), [src/urh/controller/CompareFrameController.py:305-428](), [src/urh/controller/GeneratorTabController.py:136-219]()

## Shared Data and Models

Several key data structures are shared between controllers:

1. **Protocol Analyzer Objects**: Created in the Signal tab and used in the Analysis tab
   ```python
   # In MainController:
   self.signal_protocol_dict[sig_frame] = pa
   ```

2. **Protocol Messages**: Analyzed in the Analysis tab and used in the Generator tab

3. **Project Settings**: Managed by ProjectManager and accessed by all controllers

4. **Modulators**: Created and configured in Generator tab but referenced across the application

Sources: [src/urh/controller/MainController.py:445-446](), [src/urh/controller/GeneratorTabController.py:102-118]()

## Controller Implementation Patterns

The URH controllers follow several consistent patterns:

### Tab Controller Pattern

All tab controllers follow this general pattern:
1. Initialize with references to needed controllers and managers
2. Set up UI components and models
3. Create connections for signals and slots
4. Provide methods to handle user actions and events
5. Manage domain-specific functionality

### Model-View Separation

Controllers connect models to views:
- Models represent the data (signals, protocols, message types)
- Views display the data (tables, trees, graphics scenes)
- Controllers handle user interaction and update models/views accordingly

### Signal-Based Communication

Controllers primarily communicate through Qt's signal-slot mechanism, which provides loose coupling:

```python
# Example from MainController:
self.signal_tab_controller.frame_closed.connect(self.close_signal_frame)
self.signal_tab_controller.signal_created.connect(self.on_signal_created)
```

This allows controllers to respond to events without tight coupling to other components.

Sources: [src/urh/controller/MainController.py:279-286]()

## Undo Framework

URH implements a comprehensive undo framework using QUndoStack:

```mermaid
graph TD
    UG["UndoGroup"]
    SUS["SignalUndoStack"]
    PUS["ProtocolUndoStack"]
    GUS["GeneratorUndoStack"]
    
    UG --> SUS
    UG --> PUS
    UG --> GUS
    
    STC["SignalTabController"] --> SUS
    CFC["CompareFrameController"] --> PUS
    GTC["GeneratorTabController"] --> GUS
    
    MC["MainController"] --> UG
```

Each major controller has its own undo stack for domain-specific operations. The `MainController` coordinates these through a QUndoGroup.

Sources: [src/urh/controller/MainController.py:85-89](), [src/urh/controller/GeneratorTabController.py:242-244](), [src/urh/controller/CompareFrameController.py:250-252]()

## Summary

The Core Controllers in URH form a well-structured hierarchy with the `MainController` orchestrating specialized tab controllers. These controllers handle different aspects of the signal analysis process, from signal interpretation to protocol analysis, message generation, and simulation. Communication between controllers happens primarily through PyQt signals and slots, maintaining loose coupling while allowing effective coordination of complex functionality.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/MainController.py](src/urh/controller/MainController.py)
- [src/urh/controller/SignalTabController.py](src/urh/controller/SignalTabController.py)
- [src/urh/plugins/InsertSine/InsertSinePlugin.py](src/urh/plugins/InsertSine/InsertSinePlugin.py)
- [src/urh/plugins/InsertSine/insert_sine_dialog.ui](src/urh/plugins/InsertSine/insert_sine_dialog.ui)
- [src/urh/ui/ui_main.py](src/urh/ui/ui_main.py)
- [src/urh/ui/views/EditableGraphicView.py](src/urh/ui/views/EditableGraphicView.py)
- [src/urh/ui/views/EpicGraphicView.py](src/urh/ui/views/EpicGraphicView.py)
- [src/urh/ui/views/SelectableGraphicView.py](src/urh/ui/views/SelectableGraphicView.py)
- [src/urh/ui/views/ZoomAndDropableGraphicView.py](src/urh/ui/views/ZoomAndDropableGraphicView.py)
- [src/urh/ui/views/ZoomableGraphicView.py](src/urh/ui/views/ZoomableGraphicView.py)
- [src/urh/util/Formatter.py](src/urh/util/Formatter.py)

</details>



The Universal Radio Hacker (URH) includes a flexible plugin system that allows extending the application's functionality. This page documents the plugin architecture, how to use existing plugins, and how to create custom plugins for URH.

## Plugin Architecture

The plugin system in URH is designed around a central manager class that handles plugin discovery, loading, and state management. Plugins are integrated into various parts of the application, particularly in the UI components.

### Plugin Manager

The core of the plugin system is the `PluginManager` class, which is initialized in the MainController. This manager is responsible for maintaining a list of installed plugins and their states (enabled/disabled).

```mermaid
classDiagram
    class PluginManager {
        +installed_plugins
        +is_plugin_enabled(name: str): bool
    }
    
    class MainController {
        -plugin_manager: PluginManager
        +__init__()
    }
    
    class CompareFrameController {
        -plugin_manager: PluginManager
    }
    
    class Plugin {
        +name: str
        +create_connects()
    }
    
    class SignalEditorPlugin {
        +create_connects()
    }
    
    class InsertSinePlugin {
        +insert_sine_wave_clicked: Signal
        +create_connects()
        +dialog_ui: QDialog
    }
    
    MainController "1" --* "1" PluginManager: creates and manages
    CompareFrameController "1" --o "1" PluginManager: uses
    PluginManager "1" --o "*" Plugin: manages
    Plugin <|-- SignalEditorPlugin: extends
    SignalEditorPlugin <|-- InsertSinePlugin: extends
```

Sources: [src/urh/controller/MainController.py:56-56](), [src/urh/controller/MainController.py:63-65](), [src/urh/plugins/InsertSine/InsertSinePlugin.py:10-36]()

### Plugin Integration

Plugins are integrated into the URH user interface through various controllers and views. The main controller initializes the plugin manager, which is then used throughout the application to access and check plugins.

```mermaid
sequenceDiagram
    participant MC as "MainController"
    participant PM as "PluginManager"
    participant View as "EditableGraphicView"
    participant Plugin as "InsertSinePlugin"
    
    MC->>PM: initialize
    View->>PM: is_plugin_enabled("InsertSine")
    PM-->>View: true/false
    
    alt Plugin is enabled
        View->>Plugin: create instance
        View->>Plugin: connect signals
        View->>View: add plugin action to menu
        
        Note over View,Plugin: User interacts with plugin UI
        
        View->>Plugin: trigger action
        Plugin-->>View: emit signal
        View->>View: handle plugin signal
    end
```

Sources: [src/urh/controller/MainController.py:56-56](), [src/urh/ui/views/EditableGraphicView.py:83-91](), [src/urh/ui/views/EditableGraphicView.py:153-154]()

## Plugin Types

URH currently supports several types of plugins, with different roles in the application:

### Signal Editor Plugins

Signal Editor plugins extend the functionality of the signal editing interface. These plugins inherit from the `SignalEditorPlugin` base class and can modify signal data or provide additional analysis tools.

#### InsertSinePlugin Example

The `InsertSinePlugin` is a built-in example of a Signal Editor plugin. It allows users to insert customizable sine waves into signals.

```mermaid
classDiagram
    class SignalEditorPlugin {
        +create_connects()
        +name: str
    }
    
    class InsertSinePlugin {
        +dialog_ui: QDialog
        +amplitude: float
        +frequency: float
        +phase: float
        +sample_rate: float
        +num_samples: int
        +create_connects()
        +create_dialog_connects()
        +draw_sine_wave()
        +get_insert_sine_dialog(): QDialog
        +insert_sine_wave_clicked: Signal
    }
    
    SignalEditorPlugin <|-- InsertSinePlugin: extends
```

The plugin provides a dialog for configuring the sine wave parameters:

1. Amplitude
2. Frequency
3. Phase
4. Sample rate
5. Number of samples

The plugin also shows a preview of the sine wave before insertion.

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py:17-296](), [src/urh/plugins/InsertSine/insert_sine_dialog.ui:1-201]()

## Using Plugins

### Accessing Plugins in the UI

Plugins are integrated into the URH user interface at appropriate locations. For example, the InsertSine plugin adds an action to the context menu in the signal view.

```mermaid
flowchart TD
    A["User right-clicks in Signal View"] --> B["EditableGraphicView creates context menu"]
    B --> C["Check if InsertSine plugin is enabled"]
    C -->|"Yes"| D["Add 'Insert sine wave...' to menu"]
    C -->|"No"| E["Skip InsertSine action"]
    D --> F["User selects 'Insert sine wave...'"]
    F --> G["Show InsertSine dialog"]
    G --> H["User configures sine wave"]
    H --> I["User clicks OK"]
    I --> J["Insert sine wave into signal"]
```

Sources: [src/urh/ui/views/EditableGraphicView.py:143-156](), [src/urh/ui/views/EditableGraphicView.py:243-276]()

### Plugin Configuration

Plugins can be configured through the Options dialog, which is accessible from the Edit menu. The Options dialog receives the list of installed plugins from the PluginManager.

Sources: [src/urh/controller/MainController.py:601-604]()

## Plugin Integration in Signal Processing

When a plugin like InsertSine modifies a signal, it does so through a well-defined action system that integrates with URH's undo/redo functionality.

```mermaid
flowchart TD
    A["User configures sine wave"] --> B["InsertSinePlugin.on_button_box_accept()"]
    B --> C["emit insert_sine_wave_clicked signal"]
    C --> D["EditableGraphicView.on_insert_sine_wave_clicked()"]
    D --> E["Create EditSignalAction"]
    E --> F["Push action to undo_stack"]
    F --> G["Signal is modified with sine wave"]
    G --> H["UI updates to show modified signal"]
```

The use of an undo stack allows plugin actions to be undone/redone like any other action in the application.

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py:288-291](), [src/urh/ui/views/EditableGraphicView.py:263-276]()

## Creating Custom Plugins

To create a custom plugin for URH, you need to:

1. Create a new Python file that defines a class inheriting from one of the base plugin classes (e.g., `SignalEditorPlugin`).
2. Implement the required methods, such as `create_connects()`.
3. Place the file in the appropriate plugin directory.

### Example: Signal Editor Plugin Structure

A minimal Signal Editor plugin would have the following structure:

```python
from PyQt5.QtCore import pyqtSignal
from urh.plugins.Plugin import SignalEditorPlugin

class MyCustomPlugin(SignalEditorPlugin):
    my_action_triggered = pyqtSignal()
    
    def __init__(self):
        super().__init__(name="MyCustomPlugin")
        
    def create_connects(self):
        # Create connections for any UI elements
        pass
```

The plugin would then need to be registered with the PluginManager to be discoverable in the application.

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py:17-36]()

## Plugin UI Integration

Plugins can provide their own UI components, such as dialogs for configuration. These components can be created programmatically or loaded from UI files (as in the case of InsertSinePlugin).

```mermaid
classDiagram
    class InsertSinePlugin {
        +dialog_ui: QDialog
        +get_insert_sine_dialog(): QDialog
    }
    
    class QDialog {
        +setupUi()
        +show()
    }
    
    InsertSinePlugin "1" --> "1" QDialog: creates and configures
```

For complex UIs, it's recommended to use Qt Designer to create the UI files and then load them in the plugin code.

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py:38-78](), [src/urh/plugins/InsertSine/insert_sine_dialog.ui:1-201]()

## Conclusion

The URH plugin system provides a flexible way to extend the application's functionality. It allows for the creation of custom tools and analyses that integrate seamlessly with the rest of the application. The InsertSine plugin serves as a good example of how plugins can add valuable functionality to the signal analysis workflow.

Understanding the plugin architecture is essential for developers looking to extend URH with custom functionality or for users wanting to make the most of the existing plugins.

---

# Page: Device Abstraction Layer

# Device Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/dev/BackendHandler.py](src/urh/dev/BackendHandler.py)
- [src/urh/dev/VirtualDevice.py](src/urh/dev/VirtualDevice.py)
- [src/urh/dev/config.py](src/urh/dev/config.py)
- [src/urh/dev/native/Device.py](src/urh/dev/native/Device.py)
- [src/urh/dev/native/HackRF.py](src/urh/dev/native/HackRF.py)
- [src/urh/dev/native/RTLSDR.py](src/urh/dev/native/RTLSDR.py)
- [src/urh/dev/native/RTLSDRTCP.py](src/urh/dev/native/RTLSDRTCP.py)
- [src/urh/ui/ui_options.py](src/urh/ui/ui_options.py)

</details>



The Device Abstraction Layer (DAL) in Universal Radio Hacker (URH) provides a unified interface for communicating with different Software Defined Radio (SDR) hardware. This layer enables URH to support multiple SDR devices with varying capabilities through a consistent API, allowing users to switch between devices seamlessly. For information about specific supported devices, see [Supported SDR Devices](#3.1).

## Architecture Overview

The DAL uses a layered design pattern to abstract device-specific implementations from the application logic. This design allows for adding new device support without modifying the core application.

### DAL Architecture Diagram

```mermaid
classDiagram
    class "BackendHandler" {
        +get_backends()
        +set_selected_backend()
        +DEVICE_NAMES
        -device_backends
    }
    
    class "BackendContainer" {
        +name
        +avail_backends
        +selected_backend
        +is_enabled
        +supports_rx
        +supports_tx
    }
    
    class "VirtualDevice" {
        +Mode enum
        +backend
        +name
        +start()
        +stop()
        +samples_to_send
        +frequency
        +sample_rate
        +gain
    }
    
    class "Device" {
        +Command enum
        +setup_device()
        +shutdown_device()
        +device_receive()
        +device_send()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class "HackRF" {
        +DEVICE_LIB
        +get_device_list()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class "RTLSDR" {
        +DEVICE_LIB
        +get_device_list()
        +bytes_to_iq()
    }
    
    class "NetworkSDRInterfacePlugin" {
        +start_tcp_server_for_receiving()
        +stop_tcp_server()
        +send_raw_data()
    }
    
    BackendHandler "1" -- "many" BackendContainer: contains
    BackendContainer -- "1" VirtualDevice: configures
    VirtualDevice -- "1" Device: native backend
    VirtualDevice -- "1" NetworkSDRInterfacePlugin: network backend
    Device <|-- HackRF: extends
    Device <|-- RTLSDR: extends
    Device <|-- "Other Devices...": extends
```

Sources: [src/urh/dev/BackendHandler.py:83-357](), [src/urh/dev/VirtualDevice.py:22-908](), [src/urh/dev/native/Device.py:22-770]()

## Core Components

### Device Class

The `Device` class is the foundation of the native backend implementation. It defines the interface that all SDR device implementations must adhere to.

```mermaid
classDiagram
    class "Device" {
        +DATA_TYPE: np.float32
        +DEVICE_LIB: None
        +Command enum
        +setup_device(ctrl_connection, device_identifier)
        +shutdown_device(ctrl_connection, is_tx)
        +device_receive(data_connection, ctrl_connection, dev_parameters)
        +device_send(ctrl_connection, send_config, dev_parameters)
        +bytes_to_iq(buffer)
        +iq_to_bytes(complex_samples)
        -frequency
        -sample_rate
        -bandwidth
        -gain
        -if_gain
        -baseband_gain
    }
    
    class "Command" {
        STOP
        SET_FREQUENCY
        SET_SAMPLE_RATE
        SET_BANDWIDTH
        SET_RF_GAIN
        SET_IF_GAIN
        SET_BB_GAIN
        SET_DIRECT_SAMPLING_MODE
        SET_FREQUENCY_CORRECTION
        SET_CHANNEL_INDEX
        SET_ANTENNA_INDEX
        SET_BIAS_TEE_ENABLED
    }
    
    Device -- Command: contains
```

Key features of the `Device` class:

- **Standardized Command Interface**: Defines a set of standard commands for device control
- **Device Parameters**: Manages common device parameters like frequency, sample rate, and gain
- **Data Handling**: Provides methods to convert between IQ samples and byte data
- **Multiprocessing Support**: Implements process-based communication for sending/receiving data

Sources: [src/urh/dev/native/Device.py:22-103](), [src/urh/dev/native/Device.py:152-266]()

### VirtualDevice Class

The `VirtualDevice` class acts as a wrapper around different backend implementations, providing a unified interface for the application:

```mermaid
classDiagram
    class "VirtualDevice" {
        +Mode enum
        +name: str
        +mode: Mode
        +backend: Backends
        +frequency
        +sample_rate
        +bandwidth
        +gain
        +start()
        +stop(msg)
        +data
    }
    
    class "Mode" {
        receive
        send
        spectrum
    }
    
    class "Backends" {
        none
        native
        grc
        network
    }
    
    VirtualDevice -- Mode: uses
    VirtualDevice -- Backends: uses
```

The `VirtualDevice` handles:

- **Backend Selection**: Transparently manages different backend types
- **Device Configuration**: Provides uniform access to device parameters
- **Operation Modes**: Supports receive, send, and spectrum analysis modes
- **Signal Handling**: Emits signals for device events (started, stopped, errors)

Sources: [src/urh/dev/VirtualDevice.py:16-19](), [src/urh/dev/VirtualDevice.py:22-142](), [src/urh/dev/BackendHandler.py:10-14]()

### Backend Management System

The backend management system is responsible for discovering and configuring available device backends:

```mermaid
classDiagram
    class "BackendHandler" {
        +DEVICE_NAMES
        +gnuradio_is_installed: bool
        +device_backends: dict
        +get_backends()
        +set_gnuradio_installed_status()
        +num_native_backends
    }
    
    class "BackendContainer" {
        +name: str
        +avail_backends: set
        +selected_backend: Backends
        +is_enabled: bool
        +supports_rx: bool
        +supports_tx: bool
        +set_selected_backend()
        +set_enabled()
    }
    
    BackendHandler "1" -- "many" BackendContainer: contains
```

Key aspects of the backend management:

- **Device Discovery**: Identifies available device types and their capabilities
- **Backend Selection**: Allows choosing between native, GNU Radio, or network backends
- **Capability Tracking**: Maintains information about which devices support sending/receiving

Sources: [src/urh/dev/BackendHandler.py:17-80](), [src/urh/dev/BackendHandler.py:83-357]()

## Backend Types

URH supports three types of backends for communicating with SDR hardware:

| Backend Type | Description | Use Case |
|--------------|-------------|----------|
| Native | Direct communication with device through native libraries | Maximum performance, low latency |
| GNU Radio | Uses GNU Radio framework for device interaction | Extended signal processing capabilities |
| Network | Remote access to SDR devices over network | Remote devices, distributed setups |

### Native Backend

The native backend directly communicates with SDR hardware through device-specific libraries. It provides:

- Lower latency compared to GNU Radio
- Direct access to device-specific features
- Implementation through device-specific subclasses (HackRF, RTL-SDR, etc.)

Sources: [src/urh/dev/native/Device.py:22-770](), [src/urh/dev/native/HackRF.py:1-139]()

### GNU Radio Backend

The GNU Radio backend leverages the GNU Radio signal processing framework for device communication:

- More signal processing capabilities
- Support for devices without native implementations
- Python-based scripting interface

Sources: [src/urh/dev/VirtualDevice.py:91-136]()

### Network Backend

The network backend enables remote access to SDR devices:

- TCP/IP-based communication with remote devices
- Support for distributed setups
- Implementation through NetworkSDRInterfacePlugin

Sources: [src/urh/dev/VirtualDevice.py:280-288]()

## Device Selection and Configuration Flow

The following diagram illustrates how URH selects and configures devices:

```mermaid
sequenceDiagram
    participant "UI" as UI
    participant "VirtualDevice" as VD
    participant "BackendHandler" as BH
    participant "Device Implementation" as DI
    
    UI->>BH: get_backends()
    BH->>BH: discover available devices
    BH->>UI: return device_backends
    UI->>UI: user selects device
    UI->>VD: create(name, mode, freq, sample_rate, ...)
    VD->>BH: query backend for device name
    BH->>VD: return selected_backend
    
    alt native backend
        VD->>DI: instantiate specific device class
        DI->>VD: return device instance
    else GNU Radio backend
        VD->>VD: create appropriate GR thread
    else network backend
        VD->>VD: create NetworkSDRInterfacePlugin
    end
    
    UI->>VD: configure(frequency, sample_rate, bandwidth, gain)
    VD->>DI: set parameters
    UI->>VD: start()
    
    alt receive mode
        VD->>DI: start_rx_mode()
        DI->>DI: create receive process
    else send mode
        VD->>DI: start_tx_mode(samples)
        DI->>DI: create transmit process
    end
```

Sources: [src/urh/dev/VirtualDevice.py:40-293](), [src/urh/dev/native/Device.py:665-732]()

## Data Flow Through the Device Abstraction Layer

The following diagram shows how data flows from SDR hardware through the abstraction layer:

```mermaid
flowchart TD
    subgraph "Hardware"
        SDR["SDR Device"]
    end
    
    subgraph "Device Implementation"
        NativeDevice["Device Subclass\n(e.g., HackRF, RTLSDR)"]
        IQConversion["bytes_to_iq() / iq_to_bytes()"]
    end
    
    subgraph "Abstraction Layer"
        VirtualDevice["VirtualDevice"]
        Backend["Backend\n(Native/GNU Radio/Network)"]
    end
    
    subgraph "Application"
        SignalProcessing["Signal Processing"]
        UI["User Interface"]
    end
    
    SDR <--> NativeDevice
    NativeDevice <--> IQConversion
    IQConversion <--> Backend
    Backend <--> VirtualDevice
    VirtualDevice <--> SignalProcessing
    SignalProcessing <--> UI
```

Key data flow aspects:

1. **Receiving Data**:
   - SDR hardware provides raw samples
   - Device implementation converts bytes to IQ samples
   - VirtualDevice presents unified data to application

2. **Sending Data**:
   - Application provides IQ samples for transmission
   - VirtualDevice routes to appropriate backend
   - Device implementation converts IQ samples to bytes
   - Bytes are sent to SDR hardware

Sources: [src/urh/dev/native/Device.py:152-203](), [src/urh/dev/native/Device.py:764-770]()

## Device Communication Architecture

The DAL uses a multiprocessing architecture to ensure stable device communication:

```mermaid
flowchart TD
    subgraph "Main Process"
        App["Application Logic"]
        VDevice["VirtualDevice"]
        Parent_Ctrl["Parent Control Connection"]
        Parent_Data["Parent Data Connection"]
    end
    
    subgraph "Device Process"
        DeviceFunc["device_receive() or device_send()"]
        Child_Ctrl["Child Control Connection"]
        Child_Data["Child Data Connection"]
        NativeLib["Native Device Library"]
    end
    
    App <--> VDevice
    VDevice <--> Parent_Ctrl
    VDevice <--> Parent_Data
    
    Parent_Ctrl <--> Child_Ctrl
    Parent_Data <--> Child_Data
    
    Child_Ctrl <--> DeviceFunc
    Child_Data <--> DeviceFunc
    DeviceFunc <--> NativeLib
    
    NativeLib <--> SDR["SDR Hardware"]
```

Key components:

- **Control Connection**: Bidirectional pipe for commands and status messages
- **Data Connection**: Unidirectional pipe for sample data
- **Separate Process**: Isolates device communication from the main application
- **Command Handling**: Processes commands like frequency changes, gain adjustments, etc.

Sources: [src/urh/dev/native/Device.py:152-203](), [src/urh/dev/native/Device.py:204-266]()

## Implementing Device Support

Each device implementation inherits from the base `Device` class and must implement:

1. **Required Methods**:
   - `setup_device()`: Initialize the device
   - `shutdown_device()`: Close the device
   - `bytes_to_iq()`: Convert device data to IQ samples
   - `iq_to_bytes()`: Convert IQ samples to device data format

2. **Optional Methods** depending on synchronous/asynchronous operation:
   - For synchronous devices: `prepare_sync_receive()`, `receive_sync()`, etc.
   - For asynchronous devices: `enter_async_receive_mode()`, etc.

Example implementation pattern from HackRF:

```python
class HackRF(Device):
    DEVICE_LIB = hackrf  # Native library
    ASYNCHRONOUS = True  # Operates asynchronously
    
    @classmethod
    def setup_device(cls, ctrl_connection, device_identifier):
        # Initialize the device
        
    @classmethod
    def enter_async_receive_mode(cls, data_connection, ctrl_connection):
        # Start asynchronous receiving
        
    @staticmethod
    def bytes_to_iq(buffer):
        # Convert device-specific bytes to IQ samples
```

Sources: [src/urh/dev/native/HackRF.py:11-139](), [src/urh/dev/native/RTLSDR.py:12-115]()

## Device Configuration

The DAL supports a wide range of device parameters, standardized across all devices:

| Parameter | Description | Command |
|-----------|-------------|---------|
| Frequency | Center frequency in Hz | SET_FREQUENCY |
| Sample Rate | Samples per second | SET_SAMPLE_RATE |
| Bandwidth | Filter bandwidth | SET_BANDWIDTH |
| RF Gain | Radio frequency gain | SET_RF_GAIN |
| IF Gain | Intermediate frequency gain | SET_IF_GAIN |
| Baseband Gain | Baseband gain | SET_BB_GAIN |
| Direct Sampling | Direct sampling mode | SET_DIRECT_SAMPLING_MODE |
| Frequency Correction | PPM correction | SET_FREQUENCY_CORRECTION |
| Bias Tee | Bias tee power | SET_BIAS_TEE_ENABLED |

Default parameters are defined in the config module:

Sources: [src/urh/dev/config.py:8-16](), [src/urh/dev/native/Device.py:30-43]()

## Conclusion

The Device Abstraction Layer in URH provides a flexible, extensible framework for interacting with diverse SDR hardware. Its layered architecture isolates device-specific implementation details from the application logic, enabling:

1. **Unified Interface**: Consistent API regardless of underlying hardware
2. **Multiple Backends**: Support for native, GNU Radio, and network communication
3. **Extensibility**: Easy addition of new device types
4. **Robust Operation**: Process isolation for stable device communication

This architecture allows URH to support a wide range of SDR devices while maintaining a consistent user experience across all hardware platforms.

---

# Page: Supported SDR Devices

# Supported SDR Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/cli/urh_cli.py](src/urh/cli/urh_cli.py)
- [src/urh/dev/VirtualDevice.py](src/urh/dev/VirtualDevice.py)
- [src/urh/dev/native/AirSpy.py](src/urh/dev/native/AirSpy.py)
- [src/urh/dev/native/Device.py](src/urh/dev/native/Device.py)
- [src/urh/dev/native/HackRF.py](src/urh/dev/native/HackRF.py)
- [src/urh/dev/native/LimeSDR.py](src/urh/dev/native/LimeSDR.py)
- [src/urh/dev/native/RTLSDR.py](src/urh/dev/native/RTLSDR.py)
- [src/urh/dev/native/RTLSDRTCP.py](src/urh/dev/native/RTLSDRTCP.py)
- [src/urh/dev/native/SendConfig.py](src/urh/dev/native/SendConfig.py)
- [src/urh/dev/native/SoundCard.py](src/urh/dev/native/SoundCard.py)
- [src/urh/dev/native/lib/climesdr.pxd](src/urh/dev/native/lib/climesdr.pxd)
- [src/urh/dev/native/lib/limesdr.pyx](src/urh/dev/native/lib/limesdr.pyx)
- [src/urh/models/FuzzingTableModel.py](src/urh/models/FuzzingTableModel.py)
- [src/urh/ui/views/FuzzingTableView.py](src/urh/ui/views/FuzzingTableView.py)
- [src/urh/ui/views/TableView.py](src/urh/ui/views/TableView.py)
- [tests/cli/test_cli_logic.py](tests/cli/test_cli_logic.py)
- [tests/cli/test_cli_parsing.py](tests/cli/test_cli_parsing.py)
- [tests/data/TestProjectForCLI.xml](tests/data/TestProjectForCLI.xml)
- [tests/device/TestSoundCard.py](tests/device/TestSoundCard.py)

</details>



This page documents the Software Defined Radio (SDR) devices supported by Universal Radio Hacker (URH), their specific implementations, capabilities, and integration within the device abstraction layer. For information about how backend management works, see [Backend Management](#3.2).

## Device Abstraction Overview

URH implements a flexible device abstraction layer that allows seamless interaction with multiple SDR hardware types through a unified interface. This architecture enables URH to support various SDR devices while presenting consistent functionality to the application.

The diagram below shows the key components of the device abstraction layer:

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
        +samples_to_send
        +frequency
        +sample_rate
        +bandwidth
        +gain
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
        +device_backends
        +get_backends()
        +set_selected_backend()
    }
    
    Device <|-- HackRF
    Device <|-- RTLSDR
    Device <|-- LimeSDR
    Device <|-- AirSpy
    Device <|-- RTLSDRTCP
    Device <|-- USRP
    Device <|-- PlutoSDR
    Device <|-- BladeRF
    Device <|-- SDRPlay
    Device <|-- SoundCard
    
    VirtualDevice --> BackendHandler: uses
    VirtualDevice --> Device: uses native backend
    VirtualDevice --> "NetworkSDRInterface": uses network backend
```

Sources: [src/urh/dev/native/Device.py]()`

## Supported SDR Devices

URH supports a variety of SDR devices with different capabilities and features. Below is a comprehensive list of the supported devices:

| Device     | Data Type | Async/Sync | Multi-Device | Special Features                            |
|------------|-----------|------------|--------------|---------------------------------------------|
| HackRF     | int8      | Async      | Yes          | Bias-tee, TX/RX capability                  |
| LimeSDR    | float32   | Sync       | Yes          | Multi-channel, antenna selection, TX/RX     |
| RTL-SDR    | int8      | Sync       | Yes          | Direct sampling, freq correction, bias-tee  |
| RTLSDR-TCP | int8      | Sync       | Yes          | Network connectivity, same as RTL-SDR       |
| AirSpy     | float32   | Async      | No           | High-performance RX                         |
| USRP       | float32   | Sync       | No           | Flexible RF frontend, TX/RX                 |
| BladeRF    | float32   | Sync       | No           | TX/RX capability                            |
| PlutoSDR   | float32   | Sync       | No           | TX/RX capability                            |
| SDRPlay    | float32   | Sync       | No           | High-performance RX                         |
| SoundCard  | float32   | Sync       | No           | Audio I/O (not an actual SDR)               |

Sources: [src/urh/dev/VirtualDevice.py:140-256](), [src/urh/dev/native/Device.py]()

The diagram below illustrates how these devices are instantiated in the `VirtualDevice` class:

```mermaid
flowchart TD
    subgraph "Device Selection Logic"
        Start["VirtualDevice Constructor"] --> CheckBackend["Check Backend Type"]
        CheckBackend -->|"backend == Backends.native"| CheckDeviceName["Check device name"]
        CheckDeviceName -->|"name == hackrf"| CreateHackRF["Create HackRF Instance"]
        CheckDeviceName -->|"name == rtlsdr"| CreateRTLSDR["Create RTLSDR Instance"]
        CheckDeviceName -->|"name == limesdr"| CreateLimeSDR["Create LimeSDR Instance"]
        CheckDeviceName -->|"name == rtltcp"| CreateRTLTCP["Create RTLSDRTCP Instance"]
        CheckDeviceName -->|"name == airspy"| CreateAirSpy["Create AirSpy Instance"]
        CheckDeviceName -->|"name == bladerf"| CreateBladeRF["Create BladeRF Instance"]
        CheckDeviceName -->|"name == plutosdr"| CreatePlutoSDR["Create PlutoSDR Instance"]
        CheckDeviceName -->|"name == usrp"| CreateUSRP["Create USRP Instance"]
        CheckDeviceName -->|"name == sdrplay"| CreateSDRPlay["Create SDRPlay Instance"]
        CheckDeviceName -->|"name == soundcard"| CreateSoundcard["Create SoundCard Instance"]
        CheckBackend -->|"backend == Backends.grc"| CreateGRCDevice["Create GNU Radio Device"]
        CheckBackend -->|"backend == Backends.network"| CreateNetworkDevice["Create NetworkSDRInterface"]
    end
```

Sources: [src/urh/dev/VirtualDevice.py:140-256]()

### HackRF

The HackRF is a popular SDR transceiver with both TX and RX capabilities. 

Key characteristics:
- Asynchronous operation mode
- Data type: `int8`
- Frequency range: 1 MHz to 6 GHz
- Sample rates up to 20 Msps
- Supports bias-tee functionality
- Can transmit and receive

```python
# Specialized commands for HackRF
DEVICE_METHODS.update({
    Device.Command.SET_FREQUENCY.name: "set_freq",
    Device.Command.SET_BANDWIDTH.name: "set_baseband_filter_bandwidth",
    Device.Command.SET_BIAS_TEE_ENABLED.name: "set_bias_tee",
})
```

Sources: [src/urh/dev/native/HackRF.py:12-20]()

### LimeSDR

LimeSDR is a flexible SDR platform with TX and RX capabilities, multiple channels, and antenna selection.

Key characteristics:
- Synchronous operation mode
- Data type: `float32`
- Multiple channels
- Antenna selection capability
- Provides chip temperature monitoring
- Requires calibration for optimal performance

```python
# Specialized commands for LimeSDR
DEVICE_METHODS.update({
    Device.Command.SET_FREQUENCY.name: "set_center_frequency",
    Device.Command.SET_BANDWIDTH.name: "set_lpf_bandwidth",
    Device.Command.SET_RF_GAIN.name: "set_normalized_gain",
    Device.Command.SET_CHANNEL_INDEX.name: "set_channel",
    Device.Command.SET_ANTENNA_INDEX.name: "set_antenna",
})
```

Sources: [src/urh/dev/native/LimeSDR.py:24-33](), [src/urh/dev/native/lib/limesdr.pyx]()

### RTL-SDR

The RTL-SDR is a low-cost receive-only SDR based on DVB-T TV tuner dongles with the RTL2832U chipset.

Key characteristics:
- Synchronous operation mode
- Data type: `int8`
- Receive-only functionality
- Direct sampling mode support
- Frequency correction capability
- Bias-tee support
- Bandwidth adjustment (depending on driver version)

```python
# Specialized commands for RTL-SDR
DEVICE_METHODS.update({
    Device.Command.SET_RF_GAIN.name: "set_tuner_gain",
    Device.Command.SET_RF_GAIN.name + "_get_allowed_values": "get_tuner_gains",
    Device.Command.SET_BANDWIDTH.name: "set_tuner_bandwidth",
    Device.Command.SET_FREQUENCY_CORRECTION.name: "set_freq_correction",
    Device.Command.SET_DIRECT_SAMPLING_MODE.name: "set_direct_sampling",
    Device.Command.SET_BIAS_TEE_ENABLED.name: "set_bias_tee",
})
```

Sources: [src/urh/dev/native/RTLSDR.py:15-24]()

### RTL-SDR over TCP

This implementation allows connecting to an RTL-SDR device over TCP/IP network.

Key characteristics:
- Uses the same features as regular RTL-SDR
- Allows remote operation over network
- Command mapping similar to standard RTL-SDR
- RTL_TCP_CONSTS defines the available commands

```python
RTL_TCP_CONSTS = [
    "NULL", "centerFreq", "sampleRate", "tunerGainMode", "tunerGain",
    "freqCorrection", "tunerIFGain", "testMode", "agcMode",
    "directSampling", "offsetTuning", "rtlXtalFreq", "tunerXtalFreq",
    "gainByIndex", "bandwidth", "biasTee",
]
```

Sources: [src/urh/dev/native/RTLSDRTCP.py:13-30]()

### AirSpy

AirSpy is a high-performance receive-only SDR with excellent sensitivity.

Key characteristics:
- Asynchronous operation mode
- Data type: `float32`
- Receive-only functionality
- High sample rates and sensitivity
- No adjustable bandwidth (bandwidth is tied to sample rate)

```python
# Specialized commands for AirSpy
DEVICE_METHODS.update({
    Device.Command.SET_FREQUENCY.name: "set_center_frequency",
})
# Bandwidth not supported
del DEVICE_METHODS[Device.Command.SET_BANDWIDTH.name]
```

Sources: [src/urh/dev/native/AirSpy.py:13-19]()

### Other Supported Devices

URH also supports several other SDR platforms:

#### USRP (Universal Software Radio Peripheral)
- Flexible software defined radio platform
- Data type: `float32`
- TX and RX capabilities
- Multiple front-end options

#### BladeRF
- TX and RX capable SDR platform
- Wide frequency range
- High sample rates

#### PlutoSDR
- Compact TX/RX SDR platform
- Good for portable applications
- Based on the Analog Devices AD9363

#### SDRPlay
- High-performance receive-only SDR
- Wide frequency range
- Good dynamic range

#### SoundCard
- Not a true SDR but used for audio processing
- Data type: `float32`
- Uses PyAudio for sound card access
- Limited to audio frequency ranges

Sources: [src/urh/dev/VirtualDevice.py:228-255](), [src/urh/dev/native/SoundCard.py]()

## Device Instantiation

The `VirtualDevice` class serves as a factory that creates the appropriate device instance based on the specified name and backend. This process is shown in the code snippet below:

```python
# In VirtualDevice.__init__:
if name.lower() == "hackrf":
    from urh.dev.native.HackRF import HackRF
    self.__dev = HackRF(center_freq=freq, sample_rate=sample_rate,
                        bandwidth=bandwidth, gain=gain, if_gain=if_gain,
                        baseband_gain=baseband_gain,
                        resume_on_full_receive_buffer=resume_on_full_receive_buffer)
elif name.lower() == "limesdr":
    from urh.dev.native.LimeSDR import LimeSDR
    self.__dev = LimeSDR(center_freq=freq, sample_rate=sample_rate,
                         bandwidth=bandwidth, gain=gain,
                         resume_on_full_receive_buffer=resume_on_full_receive_buffer)
# And so on for other devices...
```

Sources: [src/urh/dev/VirtualDevice.py:140-256]()

## Common Device Interface

All SDR devices share a common interface defined by the base `Device` class, providing consistent methods for:

1. **Device setup and shutdown**
   - `setup_device()`: Initializes the device
   - `shutdown_device()`: Properly closes the device

2. **Parameter configuration**
   - `set_frequency()`: Sets the center frequency
   - `set_sample_rate()`: Configures the sample rate
   - `set_bandwidth()`: Sets the filter bandwidth
   - `set_gain()`: Configures the RF gain
   - `set_if_gain()`: Sets the IF gain (if supported)
   - `set_baseband_gain()`: Configures the baseband gain

3. **Transmission and reception**
   - `start_rx_mode()`: Starts receiving
   - `stop_rx_mode()`: Stops receiving
   - `start_tx_mode()`: Starts transmitting
   - `stop_tx_mode()`: Stops transmitting

4. **Data conversion**
   - `bytes_to_iq()`: Converts raw bytes to IQ samples
   - `iq_to_bytes()`: Converts IQ samples to raw bytes

Sources: [src/urh/dev/native/Device.py:21-790]()

## Device Command Structure

Each device implementation utilizes a command enumeration for operation control. The base commands are defined in the `Device` class and can be extended or overridden by specific device implementations:

```python
class Command(Enum):
    STOP = 0
    SET_FREQUENCY = 1
    SET_SAMPLE_RATE = 2
    SET_BANDWIDTH = 3
    SET_RF_GAIN = 4
    SET_IF_GAIN = 5
    SET_BB_GAIN = 6
    SET_DIRECT_SAMPLING_MODE = 7
    SET_FREQUENCY_CORRECTION = 8
    SET_CHANNEL_INDEX = 9
    SET_ANTENNA_INDEX = 10
    SET_BIAS_TEE_ENABLED = 11
```

Sources: [src/urh/dev/native/Device.py:30-42]()

Additionally, devices can map these commands to their specific library methods using the `DEVICE_METHODS` dictionary:

```python
DEVICE_METHODS = {
    Command.SET_FREQUENCY.name: "set_center_freq",
    Command.SET_SAMPLE_RATE.name: "set_sample_rate",
    Command.SET_BANDWIDTH.name: "set_bandwidth",
    Command.SET_RF_GAIN.name: "set_rf_gain",
    Command.SET_IF_GAIN.name: {"rx": "set_if_rx_gain", "tx": "set_if_tx_gain"},
    Command.SET_BB_GAIN.name: {"rx": "set_baseband_gain"},
}
```

Sources: [src/urh/dev/native/Device.py:47-54]()

## Special Device Characteristics

### Asynchronous vs. Synchronous Operation

Devices are classified based on their operation mode:

- **Asynchronous devices** (like HackRF, AirSpy):
  - Use callback-based data transfer
  - Set `ASYNCHRONOUS = True` in their class definition
  - Implement `enter_async_receive_mode()` and `enter_async_send_mode()`

- **Synchronous devices** (like RTL-SDR, LimeSDR):
  - Use blocking data transfer methods
  - Set `ASYNCHRONOUS = False` in their class definition
  - Implement `prepare_sync_receive()`, `receive_sync()`, `prepare_sync_send()`, and `send_sync()`

Sources: [src/urh/dev/native/Device.py:44](), [src/urh/dev/native/HackRF.py:13](), [src/urh/dev/native/LimeSDR.py:23]()

### Data Types

Devices use different data types for samples, which affects precision and memory usage:

- **int8**: Used by HackRF and RTL-SDR - more memory efficient but lower precision
- **float32**: Used by LimeSDR, AirSpy, and others - higher precision but more memory intensive

Sources: [src/urh/dev/native/HackRF.py:23](), [src/urh/dev/native/LimeSDR.py:35](), [src/urh/dev/native/RTLSDR.py:27]()

### Multi-Device Support

Some devices support using multiple units simultaneously:

```python
@property
def has_multi_device_support(self):
    return hackrf.has_multi_device_support()  # For HackRF

@property
def has_multi_device_support(self):
    return True  # For LimeSDR
```

Sources: [src/urh/dev/native/HackRF.py:125-127](), [src/urh/dev/native/LimeSDR.py:153-155]()

## Using SDR Devices in URH

To use an SDR device in URH, the system creates a `VirtualDevice` instance that wraps the appropriate native device:

```python
# Create a VirtualDevice for receiving
device = VirtualDevice(
    backend_handler,
    name="HackRF",           # Device name
    mode=Mode.receive,       # Operation mode (receive or send)
    freq=433.92e6,           # Center frequency in Hz
    sample_rate=2e6,         # Sample rate in Hz
    bandwidth=2e6,           # Bandwidth in Hz
    gain=20,                 # RF gain
    if_gain=16,              # IF gain
    baseband_gain=16         # Baseband gain
)

# Start receiving
device.start()

# Stop receiving
device.stop("Stopped by user")
```

Sources: [src/urh/dev/VirtualDevice.py:40-135](), [src/urh/dev/VirtualDevice.py:763-804]()

## Extending URH with New Devices

To add support for a new SDR device to URH, you need to:

1. Create a new class that inherits from `Device`
2. Implement the required methods (setup, shutdown, receive, send)
3. Define the data type and operation mode
4. Add the device to the `VirtualDevice` class factory method

The device can then be used with the existing device abstraction layer without modifying other parts of the codebase.

Sources: [src/urh/dev/native/Device.py:21-22](), [src/urh/dev/VirtualDevice.py:140-256]()

---

# Page: Backend Management

# Backend Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/dev/BackendHandler.py](src/urh/dev/BackendHandler.py)
- [src/urh/dev/VirtualDevice.py](src/urh/dev/VirtualDevice.py)
- [src/urh/dev/config.py](src/urh/dev/config.py)
- [src/urh/dev/native/Device.py](src/urh/dev/native/Device.py)
- [src/urh/dev/native/HackRF.py](src/urh/dev/native/HackRF.py)
- [src/urh/dev/native/RTLSDR.py](src/urh/dev/native/RTLSDR.py)
- [src/urh/dev/native/RTLSDRTCP.py](src/urh/dev/native/RTLSDRTCP.py)
- [src/urh/ui/ui_options.py](src/urh/ui/ui_options.py)

</details>



This page documents how URH manages different device backends for Software-Defined Radio (SDR) hardware communication. The backend management system enables URH to interface with SDR devices through multiple methods (native libraries, GNU Radio, or network connections), providing flexibility and cross-platform support.

For information about specific supported SDR devices, see [Supported SDR Devices](#3.1). For details on the network-based SDR interface, see [Network SDR Interface](#3.3).

## Backend Architecture Overview

URH implements a flexible backend system that allows devices to be operated through three different methods:

1. **Native Backend**: Direct communication with SDR hardware using compiled C libraries
2. **GNU Radio Backend**: Using GNU Radio flowgraphs for device communication
3. **Network Backend**: Remotely controlling SDR hardware over a network connection

This architecture provides several key benefits:
- Support for devices even when native drivers aren't available for a specific platform
- Fallback options when one backend method isn't available
- Remote operation of hardware
- Consistent interface regardless of the underlying implementation

### Backend System Structure

```mermaid
graph TD
    subgraph "Application Layer"
        MainController["MainController"]
        SendRecvDialog["SendRecvDialog"]
    end
    
    subgraph "Device Abstraction Layer"
        VirtualDevice["VirtualDevice"]
        BackendHandler["BackendHandler"]
        BackendContainer["BackendContainer"]
    end
    
    subgraph "Backend Implementations"
        NativeBackend["Native Backend (Device class)"]
        GNURadioBackend["GNU Radio Backend"]
        NetworkBackend["NetworkSDRInterfacePlugin"]
    end
    
    subgraph "Native Device Implementations"
        HackRF["HackRF"]
        RTLSDR["RTL-SDR"]
        LimeSDR["LimeSDR"]
        OtherSDRs["Other SDRs..."]
    end
    
    MainController --> VirtualDevice
    SendRecvDialog --> VirtualDevice
    
    VirtualDevice --> BackendHandler
    BackendHandler --> BackendContainer
    
    VirtualDevice --> NativeBackend
    VirtualDevice --> GNURadioBackend
    VirtualDevice --> NetworkBackend
    
    NativeBackend --> HackRF
    NativeBackend --> RTLSDR
    NativeBackend --> LimeSDR
    NativeBackend --> OtherSDRs
```

Sources: [src/urh/dev/BackendHandler.py](), [src/urh/dev/VirtualDevice.py]()

## Backend Types

### Native Backend

The native backend connects directly to SDR hardware using compiled C libraries via Python bindings:

- Provides the best performance and lowest latency
- Requires device-specific libraries to be available on the system
- Operates in separate processes to avoid blocking the UI
- Communicates via pipes between processes

Supported native devices include HackRF, RTL-SDR, LimeSDR, USRP, Airspy, PlutoSDR, BladeRF, and SoundCard.

### GNU Radio Backend

The GNU Radio backend uses GNU Radio flowgraphs to interface with devices:

- Provides flexibility and access to GNU Radio's signal processing capabilities
- Requires GNU Radio to be installed
- Each device has separate send and receive implementations
- Runs in separate threads

### Network Backend

The network backend allows devices to be controlled over a network connection:

- Implemented by the `NetworkSDRInterfacePlugin`
- Uses TCP for communication
- Enables remote operation of SDR hardware
- Can operate in raw mode (IQ samples) or demodulated mode

## Backend Handler

The `BackendHandler` class is responsible for discovering, managing, and selecting available backends for each supported device.

### Backend Detection

The `BackendHandler` detects available backends for each device by:

1. **Native Backend Detection**: Attempts to import specific device libraries
2. **GNU Radio Detection**: Verifies GNU Radio installation by checking if Python can import the `gnuradio` module
3. **Device Script Detection**: Checks for GNU Radio device scripts for sending and receiving

```python
# Native backend detection example for HackRF
@property
def __hackrf_native_enabled(self) -> bool:
    try:
        from urh.dev.native.lib import hackrf
        return True
    except ImportError:
        return False
```

Sources: [src/urh/dev/BackendHandler.py:146-240]()

### Backend Container

For each device, the `BackendHandler` creates a `BackendContainer` that:

1. Stores which backends are available for that device
2. Tracks which backend is currently selected
3. Manages whether the device is enabled or disabled
4. Stores device capabilities (RX/TX support)

### Backend Management Classes

```mermaid
classDiagram
    class Backends {
        <<enum>>
        none
        native
        grc
        network
    }

    class BackendHandler {
        -device_backends: dict
        -gnuradio_is_installed: bool
        -gr_python_interpreter: str
        +get_backends()
        +set_gnuradio_installed_status()
        +num_native_backends
    }

    class BackendContainer {
        -name: str
        -avail_backends: set
        -selected_backend: Backends
        -is_enabled: bool
        +supports_rx: bool
        +supports_tx: bool
        +set_selected_backend()
        +write_settings()
        +has_gnuradio_backend
        +has_native_backend
    }

    BackendHandler --> "many" BackendContainer: contains
    BackendContainer --> Backends: uses
```

Sources: [src/urh/dev/BackendHandler.py:10-83](), [src/urh/dev/BackendHandler.py:83-358]()

## Virtual Device Layer

The `VirtualDevice` class provides a uniform interface for all backends, abstracting the differences between them. It acts as a wrapper around the backend implementations.

### Device Initialization Process

When creating a `VirtualDevice`:

1. The constructor receives device name, operation mode, and parameters
2. It queries the `BackendHandler` to determine the selected backend for the device
3. Based on the backend type and device name, it initializes the appropriate implementation
4. It connects signals between the implementation and the application

```mermaid
sequenceDiagram
    participant App as Application
    participant VD as VirtualDevice
    participant BH as BackendHandler
    participant BC as BackendContainer
    participant Backend as Device Implementation
    
    App->>VD: Create VirtualDevice(backend_handler, name, mode, params)
    VD->>BH: Get selected backend for device
    BH->>BC: Get selected_backend
    BC->>BH: Return selected_backend
    BH->>VD: Return selected backend
    
    VD->>Backend: Initialize appropriate backend implementation
    
    App->>VD: Set parameters (frequency, sample_rate, etc.)
    VD->>Backend: Forward parameter settings
    
    App->>VD: start()
    VD->>Backend: Start operation in selected mode
    VD-->>App: Emit started signal
```

Sources: [src/urh/dev/VirtualDevice.py:40-294]()

### Virtual Device Class Structure

```mermaid
classDiagram
    class Mode {
        <<enum>>
        receive
        send
        spectrum
    }

    class VirtualDevice {
        -name: str
        -mode: Mode
        -backend: Backends
        -__dev: Device or Plugin
        +started: Signal
        +stopped: Signal
        +frequency: property
        +sample_rate: property
        +bandwidth: property
        +gain: property
        +data: property
        +start()
        +stop(msg: str)
    }

    class Device {
        +Command: enum
        +DATA_TYPE
        +DEVICE_LIB
        +send_process_function
        +receive_process_function
        +start_rx_mode()
        +stop_rx_mode()
        +start_tx_mode()
        +stop_tx_mode()
    }

    VirtualDevice --> Mode: uses
    VirtualDevice --> Device: wraps
```

Sources: [src/urh/dev/VirtualDevice.py:16-22](), [src/urh/dev/native/Device.py:22-62]()

### Mode of Operation

URH supports three primary operation modes, defined in the `Mode` enum:

1. **Receive Mode**: Captures signals from the device
2. **Send Mode**: Transmits signals through the device
3. **Spectrum Mode**: Performs spectrum analysis

The `VirtualDevice` class configures the backend based on the selected mode and provides appropriate methods for data access.

### Parameter Handling

The `VirtualDevice` class provides uniform property accessors for device parameters:

```python
@property
def frequency(self):
    if self.backend in (Backends.grc, Backends.native):
        return self.__dev.frequency
    else:
        raise ValueError("Unsupported Backend")

@frequency.setter
def frequency(self, value):
    if self.backend in (Backends.grc, Backends.native):
        self.__dev.frequency = value
    elif self.backend == Backends.network:
        pass
    else:
        raise ValueError("Unsupported Backend")
```

Sources: [src/urh/dev/VirtualDevice.py:384-398]()

For native backends, these parameters are sent through a control pipe to the device process:

```python
def set_device_frequency(self, value):
    try:
        self.parent_ctrl_conn.send((self.Command.SET_FREQUENCY.name, int(value)))
    except (BrokenPipeError, OSError):
        pass
```

Sources: [src/urh/dev/native/Device.py:492-496]()

## Device Operations with Native Backend

For native backends, device operations run in separate processes to avoid blocking the UI:

```mermaid
graph TD
    subgraph "Main Process"
        VirtualDevice["VirtualDevice"]
        ParentCtrlConn["parent_ctrl_conn"]
        ParentDataConn["parent_data_conn"]
    end
    
    subgraph "Device Process"
        DeviceFunc["device_receive/device_send"]
        ChildCtrlConn["child_ctrl_conn"]
        ChildDataConn["child_data_conn"]
        DeviceLib["DEVICE_LIB (e.g., hackrf, rtlsdr)"]
    end
    
    VirtualDevice -->|"creates process with"| DeviceFunc
    ParentCtrlConn <-->|"commands/responses"| ChildCtrlConn
    ParentDataConn <--|"IQ data"| ChildDataConn
    
    DeviceFunc -->|"calls"| DeviceLib
```

Sources: [src/urh/dev/native/Device.py:152-266](), [src/urh/dev/native/Device.py:665-751]()

### Native Backend Command Processing

The native backend defines a `Command` enum for standardized device control:

```python
class Command(Enum):
    STOP = 0
    SET_FREQUENCY = 1
    SET_SAMPLE_RATE = 2
    SET_BANDWIDTH = 3
    SET_RF_GAIN = 4
    SET_IF_GAIN = 5
    SET_BB_GAIN = 6
    SET_DIRECT_SAMPLING_MODE = 7
    SET_FREQUENCY_CORRECTION = 8
    SET_CHANNEL_INDEX = 9
    SET_ANTENNA_INDEX = 10
    SET_BIAS_TEE_ENABLED = 11
```

Sources: [src/urh/dev/native/Device.py:30-42]()

Commands are processed in the device process and mapped to device-specific library calls:

```python
@classmethod
def process_command(cls, command, ctrl_connection, is_tx: bool):
    is_rx = not is_tx
    if command == cls.Command.STOP.name:
        return cls.Command.STOP.name

    tag, value = command

    try:
        if isinstance(cls.DEVICE_METHODS[tag], str):
            method_name = cls.DEVICE_METHODS[tag]
        elif isinstance(cls.DEVICE_METHODS[tag], dict):
            method_name = cls.DEVICE_METHODS[tag]["rx" if is_rx else "tx"]
        else:
            method_name = None
    except KeyError:
        method_name = None

    if method_name:
        # ... perform the operation using cls.DEVICE_LIB
```

Sources: [src/urh/dev/native/Device.py:61-98]()

## Default Configuration

URH provides default configuration values for all supported devices in `config.py`:

```python
DEFAULT_FREQUENCY = 433.92e6
DEFAULT_SAMPLE_RATE = 1e6
DEFAULT_BANDWIDTH = 1e6
DEFAULT_GAIN = 20
DEFAULT_IF_GAIN = 20
DEFAULT_BB_GAIN = 16
DEFAULT_FREQ_CORRECTION = 1
DEFAULT_DIRECT_SAMPLING_MODE = 0
```

Sources: [src/urh/dev/config.py:8-15]()

Each device type has specific configuration values and parameter ranges:

```python
DEVICE_CONFIG["HackRF"] = {
    "center_freq": dev_range(start=10, stop=6 * G, step=1),
    "sample_rate": dev_range(start=2 * M, stop=20 * M, step=1),
    "bandwidth": dev_range(start=2 * M, stop=20 * M, step=1),
    "tx_rf_gain": [0, 14],
    "rx_rf_gain": [0, 14],
    "rx_if_gain": [0, 8, 16, 24, 32, 40],
    "tx_if_gain": list(range(0, 48)),
    "rx_baseband_gain": list(range(0, 63, 2)),
    "bias_tee_enabled": [False, True],
}
```

Sources: [src/urh/dev/config.py:48-58]()

## Backend Selection UI

The device settings dialog allows users to select which backend to use for each device:

1. Native backends are preferred when available
2. GNU Radio serves as a fallback option
3. Network backend enables remote operation

The backend selection is stored in URH's settings and persists between sessions:

```python
def write_settings(self):
    settings.write(self.name + "_is_enabled", self.is_enabled)

    if self.selected_backend == Backends.grc and len(self.avail_backends) == 1:
        # if GNU Radio is the only backend available we do not save it to ini,
        # in order to auto enable native backend if a native extension is built afterwards
        pass
    else:
        settings.write(self.name + "_selected_backend", self.selected_backend.name)
```

Sources: [src/urh/ui/ui_options.py:219-236](), [src/urh/dev/BackendHandler.py:71-80]()

## Summary

The backend management system in URH provides a flexible and extensible framework for interfacing with various SDR devices. By abstracting the communication layer through the `VirtualDevice` and `BackendHandler` classes, URH offers a consistent interface regardless of the underlying implementation, allowing users to seamlessly switch between native libraries, GNU Radio, and network-based approaches as needed.

This architecture supports the wide range of SDR hardware that URH can work with, from inexpensive RTL-SDR dongles to more advanced devices like HackRF, LimeSDR, and USRP, while maintaining a unified user experience.

---

# Page: Network SDR Interface

# Network SDR Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pyinstaller_helper.py](data/pyinstaller_helper.py)
- [data/requirements.txt](data/requirements.txt)
- [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py](src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py)
- [src/urh/plugins/NetworkSDRInterface/settings.ui](src/urh/plugins/NetworkSDRInterface/settings.ui)
- [src/urh/ui/views/SimulatorMessageTableView.py](src/urh/ui/views/SimulatorMessageTableView.py)
- [tests/test_analysis_tab_GUI.py](tests/test_analysis_tab_GUI.py)
- [tests/test_generator.py](tests/test_generator.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_project_manager.py](tests/test_project_manager.py)
- [tests/test_send_recv_dialog_gui.py](tests/test_send_recv_dialog_gui.py)
- [tests/test_signal_tab_GUI.py](tests/test_signal_tab_GUI.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_simulator_tab_gui.py](tests/test_simulator_tab_gui.py)
- [tests/utils_testing.py](tests/utils_testing.py)

</details>



The Network SDR Interface is a plugin that enables Universal Radio Hacker (URH) to communicate with external applications over TCP/IP networks. This interface allows URH to send and receive radio signals without requiring physical SDR hardware, making it useful for testing, simulation, and remote operation scenarios. For information about physical device support, see [Supported SDR Devices](#3.1) and for information about backend management, see [Backend Management](#3.2).

## Purpose and Overview

The Network SDR Interface serves several key purposes:

1. **Testing and Simulation**: Allows testing of radio protocols without physical SDR hardware
2. **Remote SDR Operation**: Enables control of SDR devices connected to remote machines
3. **Integration**: Facilitates integration with other software that supports TCP communication
4. **Development**: Provides a convenient way to develop and test URH features without hardware

## Architecture

The Network SDR Interface is implemented as a plugin within URH's device abstraction layer.

### Component Architecture

```mermaid
graph TD
    subgraph "URH Device Abstraction Layer"
        BackendHandler["BackendHandler"]
        VirtualDevice["VirtualDevice"]
        Device["Device (Base Class)"]
        NSDRIP["NetworkSDRInterfacePlugin"]
    end
    
    subgraph "Dialog Controllers"
        SendDialog["SendDialog"]
        ReceiveDialog["ReceiveDialog"]
        SpectrumDialog["SpectrumDialogController"]
        Simulator["SimulatorTabController"]
        Protocol["ProtocolSniffer"]
    end
    
    subgraph "External Systems"
        ExtApp["External Application"]
        RemoteSDR["Remote SDR"]
    end
    
    BackendHandler --> VirtualDevice
    VirtualDevice --> Device
    VirtualDevice --> NSDRIP
    
    NSDRIP --> SendDialog
    NSDRIP --> ReceiveDialog
    NSDRIP --> SpectrumDialog
    NSDRIP --> Simulator
    NSDRIP --> Protocol
    
    NSDRIP <-->|"TCP/IP"| ExtApp
    ExtApp <-->|"Optional"| RemoteSDR
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:68-179](), [tests/test_send_recv_dialog_gui.py:142-149]()

### Class Structure

```mermaid
classDiagram
    class SDRPlugin {
        +name: str
        +create_connects()
    }
    
    class NetworkSDRInterfacePlugin {
        +DATA_TYPE: numpy.float32
        +NETWORK_SDR_NAME: str = "Network SDR"
        -client_ip: str
        -client_port: int
        -server_ip: str
        -server_port: int
        -raw_mode: bool
        -is_sending: bool
        -receive_buffer: IQArray
        -received_bits: list
        +start_tcp_server_for_receiving()
        +stop_tcp_server()
        +send_raw_data(data, num_repeats)
        +send_raw_data_continuously()
        +start_message_sending_thread()
        +stop_sending_thread()
        +bytearray_to_bit_str()
        +bit_str_to_bytearray()
    }
    
    class MyTCPHandler {
        +handle()
    }
    
    class VirtualDevice {
        +backend
        +start()
        +stop()
        +samples_to_send
        +frequency
        +sample_rate
        +gain
    }
    
    SDRPlugin <|-- NetworkSDRInterfacePlugin
    NetworkSDRInterfacePlugin *-- MyTCPHandler
    VirtualDevice --> NetworkSDRInterfacePlugin : uses
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:18-455]()

## Communication Model

The Network SDR Interface implements a client-server model for TCP communication:

```mermaid
sequenceDiagram
    participant U as "URH"
    participant E as "External Application"
    
    Note over U, E: Receiving Mode (URH as Server)
    U->>U: start_tcp_server_for_receiving()
    E->>U: Connect to server port
    E->>U: Send data (IQ samples or bits)
    U->>U: Process received data
    
    Note over U, E: Sending Mode (URH as Client)
    U->>U: prepare_send_connection()
    U->>E: Connect to client IP:port
    U->>E: Send data (IQ samples or bits)
    U->>U: Close connection
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:207-240](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:241-332]()

## Features

The Network SDR Interface provides several key features:

1. **Dual Mode Operation**: 
   - **Raw Mode**: Sends and receives IQ samples (complex values)
   - **Protocol Mode**: Sends and receives bit sequences for protocol analysis

2. **Transmission Options**:
   - **Single Transmission**: Send data once
   - **Repeating Transmission**: Send data multiple times
   - **Continuous Transmission**: Send data continuously using a ring buffer

3. **Threaded Operation**: Uses separate threads for sending and receiving to prevent UI blocking

4. **Configurable Parameters**: IP addresses, port numbers, and transmission parameters

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:108-136](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:241-332](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:333-373]()

## Configuration

The Network SDR Interface can be configured through its settings UI:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Client IP | IP address to connect to when sending data | 127.0.0.1 |
| Client Port | Port to connect to when sending data | 2222 |
| Server IP | IP address to listen on when receiving data | any |
| Server Port | Port to listen on when receiving data | 4444 |

The settings are stored in QSettings and are persistent across sessions.

Sources: [src/urh/plugins/NetworkSDRInterface/settings.ui:36-164](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:81-93](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:432-449]()

## Usage in URH

### Send/Receive Dialog

In URH's Send/Receive Dialog, you can select "Network SDR" as the device to:
- Send captured signals to an external application
- Receive signals from an external application for analysis

```mermaid
graph TD
    subgraph "Send/Receive Dialog"
        DeviceSelector["Device Selector"]
        NetworkSDR["Network SDR"]
        IPSettings["IP/Port Settings"]
        DataView["Signal View"]
    end
    
    DeviceSelector -->|"Select"| NetworkSDR
    NetworkSDR --> IPSettings
    NetworkSDR -->|"Send/Receive"| DataView
    NetworkSDR <-->|"TCP/IP"| ExtApp["External Application"]
```

Sources: [tests/test_send_recv_dialog_gui.py:142-246]()

### Simulator

In the URH Simulator, the Network SDR Interface enables:
- Simulation of multi-participant scenarios
- Testing of protocol implementations through TCP communication
- Sending and receiving messages between simulated participants

### Protocol Sniffer

The Network SDR Interface can be used by the Protocol Sniffer to:
- Capture protocol messages from external applications
- Analyze and decode protocols in real-time
- Feed captured data into URH's protocol analysis tools

Sources: [tests/test_simulator.py:84-107](), [tests/test_send_recv_dialog_gui.py:300-366]()

## Implementation Details

### TCP Server Implementation

The TCP server is implemented using Python's `socketserver` module. When receiving data:

1. The server creates a new thread for handling incoming connections
2. In raw mode, received data is interpreted as IQ samples and stored in a buffer
3. In non-raw mode, received data is interpreted as bit strings

```python
# Simplified server start logic
def start_tcp_server_for_receiving(self):
    self.server = socketserver.TCPServer((self.server_ip, self.server_port), self.MyTCPHandler)
    self.server.socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    
    if self.raw_mode:
        self.server.receive_buffer = self.receive_buffer
        self.server.current_receive_index = 0
    else:
        self.server.received_bits = self.received_bits

    self.server_thread = threading.Thread(target=self.server.serve_forever)
    self.server_thread.daemon = True
    self.server_thread.start()
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:207-224]()

### TCP Client Implementation

The TCP client is implemented using Python's `socket` module for sending data:

1. A socket connection is established to the configured IP and port
2. Data is sent through the socket
3. For continuous sending, a ring buffer is used to manage data flow

```python
# Simplified send connection preparation
def prepare_send_connection(self):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.connect((self.client_ip, self.client_port))
        return sock
    except Exception as e:
        msg = "Could not establish connection " + str(e)
        self.error_occurred.emit(msg)
        logger.error(msg)
        return None
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:261-272]()

## Example Use Cases

### Testing Without Physical SDR Hardware

1. Generate a signal in URH
2. Configure the Network SDR Interface to send to a local port
3. Set up another instance of URH to receive from that port
4. Analyze the received signal

### Integration with GNU Radio

1. Create a GNU Radio flowgraph with a TCP Source/Sink
2. Configure URH's Network SDR Interface to connect to the GNU Radio TCP blocks
3. Process signals in GNU Radio and analyze results in URH

### Remote SDR Operation

1. Set up a server program on a machine with an SDR that forwards data over TCP
2. Configure URH to connect to this server
3. Control and receive data from the remote SDR

Sources: [tests/test_send_recv_dialog_gui.py:152-184](), [tests/test_simulator.py:180-311]()

## Summary

The Network SDR Interface provides a flexible way to integrate URH with other applications and remote SDR hardware. By using standard TCP/IP communication, it enables a wide range of use cases from simple testing to complex distributed systems, all without requiring physical SDR hardware to be directly connected to the computer running URH.

---

# Page: Signal Processing

# Signal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/widgets/SignalFrame.py](src/urh/controller/widgets/SignalFrame.py)
- [src/urh/signalprocessing/Signal.py](src/urh/signalprocessing/Signal.py)
- [src/urh/ui/ui_signal_frame.py](src/urh/ui/ui_signal_frame.py)
- [src/urh/ui/views/TextEditProtocolView.py](src/urh/ui/views/TextEditProtocolView.py)
- [src/urh/util/FileOperator.py](src/urh/util/FileOperator.py)

</details>



This page documents the signal processing capabilities within Universal Radio Hacker (URH), focusing on how signals are acquired, visualized, and processed. This section covers the core signal processing functionality, while detailed information about specific representation formats can be found in [Signal Representation](#4.1) and details about demodulation methods are available in [Demodulation](#4.2).

## Signal Processing Overview

Signal processing in URH centers around the `Signal` class, which provides the foundation for loading, manipulating, and analyzing wireless signals. The application supports various input formats and offers multiple visualization and analysis tools.

```mermaid
flowchart TD
    subgraph "Signal Sources"
        SDR["SDR Hardware"]
        Files["Signal Files"]
        Network["Network Socket"]
    end

    subgraph "Signal Processing Core"
        Signal["Signal Class"]
        IQArray["IQArray"]
        SignalFrame["SignalFrame UI"]
    end

    subgraph "Signal Operations"
        Filter["Filtering"]
        Demod["Demodulation"]
        AutoDetect["Auto Detection"]
        Save["Save/Export"]
    end

    SDR --> Signal
    Files --> Signal
    Network --> Signal
    
    Signal --> |"Contains"| IQArray
    Signal --> |"Displayed in"| SignalFrame
    
    SignalFrame --> Filter
    SignalFrame --> Demod
    SignalFrame --> AutoDetect
    SignalFrame --> Save

    Filter --> Signal
    Demod --> |"quad_demod()"| Signal
    AutoDetect --> |"auto_detect()"| Signal
    Save --> |"save/save_as"| Signal
```

Sources: [src/urh/signalprocessing/Signal.py](), [src/urh/controller/widgets/SignalFrame.py]()

## Signal Class

The `Signal` class is the fundamental component for signal processing in URH. It encapsulates the raw signal data and provides methods for manipulating and analyzing the signal.

```mermaid
classDiagram
    class Signal {
        +IQArray iq_array
        +String name
        +float sample_rate
        +float noise_threshold
        +String modulation_type
        +int samples_per_symbol
        +int bits_per_symbol
        +float center
        +float center_spacing
        +quad_demod()
        +auto_detect()
        +filter_range()
        +save()
        +create_new()
    }
    
    class IQArray {
        +data
        +dtype
        +real
        +imag
        +magnitudes
        +from_file()
        +export_to_wav()
        +export_to_sub()
    }
    
    Signal --> "1" IQArray: contains
```

Sources: [src/urh/signalprocessing/Signal.py:21-665]()

The `Signal` class has several key attributes:

| Attribute | Description |
|-----------|-------------|
| `iq_array` | An `IQArray` containing the I/Q samples |
| `sample_rate` | The sample rate in Hz |
| `modulation_type` | The modulation type (ASK, FSK, PSK) |
| `samples_per_symbol` | Number of samples per symbol |
| `bits_per_symbol` | Number of bits per symbol (for higher-order modulations) |
| `noise_threshold` | Threshold for noise elimination |
| `center` | Center value for demodulation |

Sources: [src/urh/signalprocessing/Signal.py:41-104]()

## Signal Loading and File Formats

URH supports loading signals from various file formats:

```mermaid
flowchart TD
    Signal["Signal Constructor"] --> Complex["Complex File\n(.complex/.complex16s/etc.)"]
    Signal --> WAV["WAV File\n(.wav/.wave)"]
    Signal --> SUB["Flipper Zero RAW\n(.sub)"]
    Signal --> COCO["Compressed Complex\n(.coco)"]
    
    Complex --> |"__load_complex_file()"| IQArray["IQArray.from_file()"]
    WAV --> |"__load_wav_file()"| IQProcessing["Process WAV data"]
    SUB --> |"__load_sub_file()"| OOKProcessing["Process OOK data"]
    COCO --> |"__load_compressed_complex()"| TarExtract["Extract and load"]
```

Sources: [src/urh/signalprocessing/Signal.py:84-214](), [src/urh/util/FileOperator.py:19-59]()

The supported file formats include:

| Format | File Extension | Description |
|--------|----------------|-------------|
| Complex16 signed | .complex16s, .cs8 | 8-bit I/Q samples (int8) |
| Complex16 unsigned | .complex16u, .cu8 | 8-bit I/Q samples (uint8) |
| Complex32 signed | .complex32s, .cs16 | 16-bit I/Q samples (int16) |
| Complex32 unsigned | .complex32u, .cu16 | 16-bit I/Q samples (uint16) |
| Complex | .complex | 32-bit float I/Q samples |
| WAV | .wav, .wave | Waveform Audio File Format |
| SUB | .sub | Flipper Zero SubGHz RAW format |
| Compressed | .coco | Compressed complex file |

Sources: [src/urh/util/FileOperator.py:19-51]()

## Signal Visualization

URH provides multiple ways to visualize signals through the `SignalFrame` component:

```mermaid
flowchart LR
    SignalFrame["SignalFrame UI"] --> Views["View Selection"]
    Views --> Analog["Analog View"]
    Views --> Demodulated["Demodulated View"]
    Views --> Spectrogram["Spectrogram View"]
    Views --> IQ["I/Q View"]
    
    SignalFrame --> Controls["Signal Controls"]
    Controls --> Parameters["Parameter Controls\n- Modulation Type\n- Samples per Symbol\n- Center\n- Noise Threshold"]
    Controls --> ViewOptions["View Options\n- Y-Scale\n- X-Zoom\n- Selection"]
    Controls --> Processing["Processing Buttons\n- Filter\n- Auto-detect\n- Replay"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:58-187](), [src/urh/ui/ui_signal_frame.py:728-733]()

The signal visualization modes include:

1. **Analog View**: Shows the analog waveform of the signal
2. **Demodulated View**: Shows the demodulated signal
3. **Spectrogram View**: Shows a time-frequency representation
4. **I/Q View**: Shows the I and Q components separately

Sources: [src/urh/ui/ui_signal_frame.py:728-733](), [src/urh/controller/widgets/SignalFrame.py:952-975]()

## Signal Processing Operations

### Automatic Detection

URH can automatically detect signal parameters using the `auto_detect()` method:

```mermaid
flowchart TD
    AutoDetect["auto_detect()"] --> DetectModulation{"Detect\nModulation?"}
    AutoDetect --> DetectNoise{"Detect\nNoise?"}
    
    DetectModulation -->|"Yes"| ModulationEstimation["Estimate modulation type"]
    DetectNoise -->|"Yes"| NoiseEstimation["Estimate noise threshold"]
    
    ModulationEstimation --> Parameters["Update Signal Parameters"]
    NoiseEstimation --> Parameters
    
    Parameters --> Center["Set center"]
    Parameters --> Tolerance["Set tolerance"]
    Parameters --> BitLength["Set samples_per_symbol"]
```

Sources: [src/urh/signalprocessing/Signal.py:537-571](), [src/urh/controller/widgets/SignalFrame.py:978-1002]()

### Demodulation

The signal is demodulated using the `quad_demod()` method, which applies the appropriate demodulation algorithm based on the modulation type:

```mermaid
flowchart TD
    QuadDemod["quad_demod()"] --> CheckNoise{"Noise threshold\n< max_magnitude?"}
    
    CheckNoise -->|"Yes"| AFPDemod["afp_demod()\nCythonized function"]
    CheckNoise -->|"No"| ZeroArray["Return zero array"]
    
    AFPDemod --> ModulationType{"Modulation Type"}
    ModulationType -->|"ASK"| ASKDemod["ASK Demodulation"]
    ModulationType -->|"FSK"| FSKDemod["FSK Demodulation"]
    ModulationType -->|"PSK"| PSKDemod["PSK Demodulation"]
```

Sources: [src/urh/signalprocessing/Signal.py:474-484]()

### Filtering

The `filter_range()` method allows applying filtering to a specific range of the signal:

```mermaid
flowchart LR
    FilterRange["filter_range()"] --> ApplyFilter["Apply FIR filter\nto selected range"]
    ApplyFilter --> Redemodulate["Redemodulate\nfiltered range"]
    Redemodulate --> UpdateSignal["Update signal\nand UI"]
```

Sources: [src/urh/signalprocessing/Signal.py:642-651](), [src/urh/controller/widgets/SignalFrame.py:425-452]()

## Signal Manipulation

URH provides several methods for manipulating signals:

```mermaid
flowchart TD
    Signal["Signal"] --> Create["create_new()\nCreate new signal\nfrom selection"]
    Signal --> Delete["delete_range()\nDelete samples"]
    Signal --> Mute["mute_range()\nSet samples to zero"]
    Signal --> Crop["crop_to_range()\nKeep only selection"]
    Signal --> Insert["insert_data()\nInsert samples"]
```

Sources: [src/urh/signalprocessing/Signal.py:508-651]()

Each manipulation operation invalidates the signal cache and triggers UI updates to reflect the changes:

Sources: [src/urh/signalprocessing/Signal.py:653-657](), [src/urh/controller/widgets/SignalFrame.py:564-569]()

## Signal Export and Playback

URH allows saving signals in various formats and replaying them through SDR devices:

```mermaid
flowchart TD
    Export["Export Options"] --> SaveSignal["save_signal()\nSave in original format"]
    Export --> SaveAs["save_signal_as()\nSave with new name/format"]
    Export --> ExportDemod["export_demodulated()\nExport demodulated signal"]
    
    SaveSignal --> FileOperator["FileOperator.save_signal()"]
    SaveAs --> FileDialog["Ask file name and format"]
    FileDialog --> FileOperator
    ExportDemod --> WAVExport["Export as WAV"]
    ExportDemod --> SUBExport["Export as Flipper SUB"]
    
    Replay["btn_replay_clicked()"] --> SendDialog["Open Send Dialog"]
    SendDialog --> SDRDevice["Transmit via SDR device"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:594-638](), [src/urh/controller/widgets/SignalFrame.py:1004-1022](), [src/urh/util/FileOperator.py:183-208]()

## Signal Parameters

The `Signal` class contains various parameters that affect signal processing:

| Parameter | Method | Description |
|-----------|--------|-------------|
| `noise_threshold` | `set_noise_threshold()` | Threshold for noise elimination |
| `center` | `set_center()` | Center value for demodulation |
| `tolerance` | `set_tolerance()` | Error tolerance for pulse length detection |
| `samples_per_symbol` | `set_samples_per_symbol()` | Number of samples per symbol |
| `bits_per_symbol` | `set_bits_per_symbol()` | Number of bits per symbol |
| `center_spacing` | `set_center_spacing()` | Spacing between centers for higher-order modulations |
| `modulation_type` | `set_modulation_type()` | Modulation type (ASK, FSK, PSK) |

Sources: [src/urh/signalprocessing/Signal.py:215-330](), [src/urh/controller/widgets/SignalFrame.py:387-413]()

## Signal Frame UI Interaction

The `SignalFrame` class provides the UI for interacting with signals. It connects user actions to signal processing functions:

```mermaid
flowchart TD
    SignalFrame["SignalFrame"] --> GVSignal["gvSignal\nGraphicsView"]
    SignalFrame --> Controls["Parameter Controls"]
    SignalFrame --> Operations["Signal Operations"]
    
    GVSignal --> SelectionChanged["Selection changed"]
    GVSignal --> ZoomChanged["Zoom changed"]
    GVSignal --> SetCenter["Set center"]
    
    Controls --> ModulationChanged["Modulation changed"]
    Controls --> ParametersChanged["Parameters changed"]
    
    Operations --> FilterClicked["Filter clicked"]
    Operations --> AutoDetectClicked["Auto-detect clicked"]
    Operations --> ReplayClicked["Replay clicked"]
    
    SelectionChanged --> UpdateUI["Update UI"]
    ZoomChanged --> UpdateUI
    SetCenter --> UpdateSignal["Update Signal"]
    
    ModulationChanged --> UpdateSignal
    ParametersChanged --> UpdateSignal
    
    FilterClicked --> ApplyFilter["Apply filter"]
    AutoDetectClicked --> DetectParams["Detect parameters"]
    ReplayClicked --> SendSignal["Send signal"]
    
    ApplyFilter --> UpdateSignal
    DetectParams --> UpdateSignal
    SendSignal --> OpenSendDialog["Open Send Dialog"]
```

Sources: [src/urh/controller/widgets/SignalFrame.py:223-385](), [src/urh/controller/widgets/SignalFrame.py:978-1022]()

## Conclusion

The signal processing subsystem in URH provides comprehensive tools for loading, visualizing, manipulating, and analyzing wireless signals. The `Signal` class forms the core of this subsystem, with the `SignalFrame` providing the user interface for interaction. Through this interface, users can perform various signal processing operations, including demodulation, filtering, parameter detection, and signal manipulation.

For more detailed information about specific aspects of signal processing, refer to [Signal Representation](#4.1) and [Demodulation](#4.2).

---

# Page: Signal Representation

# Signal Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/SignalTabController.py](src/urh/controller/SignalTabController.py)
- [src/urh/controller/widgets/SignalFrame.py](src/urh/controller/widgets/SignalFrame.py)
- [src/urh/plugins/InsertSine/InsertSinePlugin.py](src/urh/plugins/InsertSine/InsertSinePlugin.py)
- [src/urh/plugins/InsertSine/insert_sine_dialog.ui](src/urh/plugins/InsertSine/insert_sine_dialog.ui)
- [src/urh/signalprocessing/Signal.py](src/urh/signalprocessing/Signal.py)
- [src/urh/ui/views/EditableGraphicView.py](src/urh/ui/views/EditableGraphicView.py)
- [src/urh/ui/views/EpicGraphicView.py](src/urh/ui/views/EpicGraphicView.py)
- [src/urh/ui/views/SelectableGraphicView.py](src/urh/ui/views/SelectableGraphicView.py)
- [src/urh/ui/views/ZoomAndDropableGraphicView.py](src/urh/ui/views/ZoomAndDropableGraphicView.py)
- [src/urh/ui/views/ZoomableGraphicView.py](src/urh/ui/views/ZoomableGraphicView.py)
- [src/urh/util/FileOperator.py](src/urh/util/FileOperator.py)
- [src/urh/util/Formatter.py](src/urh/util/Formatter.py)

</details>



This document describes how radio signals are represented, stored, and manipulated within the Universal Radio Hacker (URH). It explains the core signal data structures, supported file formats, and signal processing capabilities. For information about demodulation techniques, see [Demodulation](#4.2).

## Core Signal Structure

At the heart of URH's signal processing is the `Signal` class which serves as the primary representation of radio signals. This class encapsulates all aspects of a signal including its raw data, parameters, and metadata.

### Signal Class

The `Signal` class represents a loaded signal and provides an interface for manipulating and analyzing it. The class contains key properties such as:

- Modulation type (ASK, FSK, PSK, QAM)
- Sample rate
- Noise threshold
- Samples per symbol
- Center and tolerance values

```mermaid
classDiagram
    class Signal {
        +iq_array: IQArray
        +filename: str
        +name: str
        +modulation_type: str
        +sample_rate: float
        +bits_per_symbol: int
        +center: float
        +tolerance: int
        +samples_per_symbol: int
        +noise_threshold: float
        +already_demodulated: bool
        +auto_detect()
        +quad_demod()
        +save()
        +create_new()
    }
```

Sources: [src/urh/signalprocessing/Signal.py:21-665]()

### IQArray: The Signal Data Container

Signal data is stored in the `IQArray` class, which is a wrapper around NumPy arrays to represent in-phase (I) and quadrature (Q) components of a signal. The IQArray provides methods for accessing and manipulating the signal samples.

```mermaid
classDiagram
    class IQArray {
        +data: ndarray
        +real: ndarray
        +imag: ndarray
        +dtype
        +num_samples: int
        +magnitudes: ndarray
        +magnitudes_normalized: ndarray
        +from_file(filename): IQArray
        +convert_to(target_dtype): IQArray
        +apply_mask(mask)
        +insert_subarray(pos, subarray)
        +subarray(start, end, step): IQArray
    }
    
    Signal "1" *-- "1" IQArray : contains
```

The IQArray supports various operations:
- Converting between different data types (int8, uint8, float32, etc.)
- Extracting subarrays
- Applying masks
- Calculating magnitude values
- Converting to and from file formats

Sources: [src/urh/signalprocessing/Signal.py:67-112](), [src/urh/signalprocessing/Signal.py:607-615]()

## Signal Loading and File Formats

URH supports multiple file formats for signal data, each handled by specific loading methods in the `Signal` class.

### Supported File Formats

```mermaid
flowchart TB
    subgraph "Signal Loading"
        FileInput["Input File"]
        ComplexFile["Complex File (.complex)"]
        WAVFile["WAV File (.wav)"]
        SUBFile["Sub-GHz File (.sub)"]
        CompressedFile["Compressed Complex (.coco)"]
        
        FileInput --> DetectFormat["Detect Format"]
        DetectFormat --> ComplexFile
        DetectFormat --> WAVFile
        DetectFormat --> SUBFile
        DetectFormat --> CompressedFile
        
        ComplexFile --> LoadComplex["Load Complex Data"]
        WAVFile --> LoadWAV["Load WAV Data"]
        SUBFile --> LoadSUB["Load SUB Data"]
        CompressedFile --> LoadCompressed["Extract and Load"]
        
        LoadComplex --> IQArray
        LoadWAV --> IQArray
        LoadSUB --> IQArray
        LoadCompressed --> IQArray
        
        IQArray --> Signal
    end
```

The file formats supported include:
- Complex files (`.complex`, `.complex16s`, `.complex16u`, etc.)
- WAV audio files (`.wav`) - both I/Q and real-only formats
- Sub-GHz files (`.sub`) used by Flipper Zero
- Compressed complex files (`.coco`)

Each format is handled by a specific loading method:
- `__load_complex_file` - Loads binary complex samples
- `__load_wav_file` - Extracts samples from WAV audio files
- `__load_sub_file` - Parses Flipper Zero RAW OOK format
- `__load_compressed_complex` - Extracts from compressed tar archives

Sources: [src/urh/signalprocessing/Signal.py:111-213](), [src/urh/util/FileOperator.py:18-26](), [src/urh/util/FileOperator.py:183-195]()

## Signal Parameters and Properties

Signals in URH have several key parameters that control how they are processed and interpreted:

| Parameter | Description | Default |
|-----------|-------------|---------|
| Modulation Type | Type of modulation (ASK, FSK, PSK, QAM) | FSK |
| Sample Rate | Samples per second | 1,000,000 |
| Samples per Symbol | Number of samples that constitute one symbol | 100 |
| Center | Reference value for demodulation | 0 |
| Tolerance | Acceptable deviation from center | 5 |
| Noise Threshold | Threshold for distinguishing signal from noise | Auto-detected |
| Bits per Symbol | Number of bits encoded in each symbol | 1 |

These parameters are accessible through properties in the `Signal` class, which emit signals when changed to update the UI:

```mermaid
flowchart LR
    subgraph "Signal Parameter Updates"
        ParameterChange["Parameter Change"]
        SignalUpdate["Update Signal"]
        EmitChangeSignal["Emit Qt Signal"]
        UIUpdate["Update UI"]
        ProtocolUpdate["Update Protocol Analysis"]
        
        ParameterChange --> SignalUpdate
        SignalUpdate --> EmitChangeSignal
        EmitChangeSignal --> UIUpdate
        EmitChangeSignal --> ProtocolUpdate
    end
```

Sources: [src/urh/signalprocessing/Signal.py:215-418](), [src/urh/controller/widgets/SignalFrame.py:387-413]()

## Signal Manipulation and Editing

URH provides several operations for manipulating signals:

### Editing Operations

```mermaid
flowchart TB
    subgraph "Signal Editing Operations"
        Signal["Signal"]
        
        Crop["Crop to Range"]
        Delete["Delete Range"]
        Mute["Mute Range"]
        Filter["Filter Range"]
        Insert["Insert Data"]
        
        Signal --> Crop
        Signal --> Delete
        Signal --> Mute
        Signal --> Filter
        Signal --> Insert
        
        Crop --> UpdatedSignal["Updated Signal"]
        Delete --> UpdatedSignal
        Mute --> UpdatedSignal
        Filter --> UpdatedSignal
        Insert --> UpdatedSignal
        
        UpdatedSignal --> InvalidateCache["Invalidate Caches"]
        InvalidateCache --> NotifyUI["Notify UI"]
    end
```

The main editing operations include:
- **Crop**: Trim signal to selected range
- **Delete**: Remove a range of samples
- **Mute**: Set a range of samples to zero
- **Filter**: Apply a filter to a range of samples
- **Insert**: Insert data at a specific position

Each operation modifies the underlying `IQArray` and triggers UI updates.

Sources: [src/urh/signalprocessing/Signal.py:608-656](), [src/urh/ui/views/EditableGraphicView.py:302-341]()

### Specialized Operations

In addition to basic editing, URH provides specialized operations:

- **Insert Sine Wave**: Generate and insert a sine wave at a specified position with customizable parameters (amplitude, frequency, phase)
- **Estimate Frequency**: Analyze a portion of the signal to determine its frequency
- **Create New Signal**: Create a new signal from a selection of an existing one

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py:159-177](), [src/urh/signalprocessing/Signal.py:578-586](), [src/urh/signalprocessing/Signal.py:508-528]()

## Signal Visualization

Signals can be displayed in different ways in the URH interface:

### View Types

```mermaid
flowchart TB
    subgraph "Signal Visualization"
        Signal["Signal Data"]
        
        AnalogView["Analog View"]
        IQView["I/Q View"]
        SpectrogramView["Spectrogram View"]
        DemodView["Demodulated View"]
        
        Signal --> AnalogView
        Signal --> IQView
        Signal --> SpectrogramView
        Signal --> DemodView
        
        AnalogView --> Display["Signal Display"]
        IQView --> Display
        SpectrogramView --> Display
        DemodView --> Display
    end
```

The main view types include:
- **Analog View**: Displays the magnitude of the signal
- **I/Q View**: Displays the in-phase and quadrature components separately
- **Spectrogram View**: Shows a time-frequency representation of the signal
- **Demodulated View**: Shows the demodulated signal (based on the configured modulation type)

Sources: [src/urh/controller/widgets/SignalFrame.py:629-653](), [src/urh/controller/widgets/SignalFrame.py:777-803]()

### UI Components

The signal visualization is handled by a hierarchy of UI components:

```mermaid
classDiagram
    class ZoomableGraphicView {
        +zoom()
        +show_full_scene()
        +autofit_view()
    }
    
    class SelectableGraphicView {
        +selection_area: HorizontalSelection
        +set_horizontal_selection()
        +set_vertical_selection()
    }
    
    class EditableGraphicView {
        +signal: Signal
        +copy_action
        +paste_action
        +delete_action
        +save_as_action
    }
    
    class EpicGraphicView {
        +save_enabled: bool
        +create_new_signal_enabled: bool
        +y_sep: int
    }
    
    ZoomableGraphicView <|-- SelectableGraphicView
    SelectableGraphicView <|-- EditableGraphicView
    EditableGraphicView <|-- EpicGraphicView
    
    class SignalFrame {
        +proto_analyzer: ProtocolAnalyzer
        +signal: Signal
        +ui: Ui_SignalFrame
        +scene_manager: SignalSceneManager
        +draw_signal()
        +draw_spectrogram()
        +show_protocol()
    }
    
    SignalFrame *-- EpicGraphicView
```

These components work together to provide a rich interactive experience for signal visualization and editing:

- **ZoomableGraphicView**: Provides zooming functionality
- **SelectableGraphicView**: Adds selection capabilities
- **EditableGraphicView**: Adds editing operations (copy, paste, delete, etc.)
- **EpicGraphicView**: Specialized view for the Signal frame
- **SignalFrame**: Container for the signal display and controls

Sources: [src/urh/ui/views/ZoomableGraphicView.py:10-223](), [src/urh/ui/views/SelectableGraphicView.py:12-368](), [src/urh/ui/views/EditableGraphicView.py:14-366](), [src/urh/ui/views/EpicGraphicView.py:11-113](), [src/urh/controller/widgets/SignalFrame.py:58-828]()

## Integration with the Rest of URH

The Signal class is a central component in URH and integrates with many other parts of the system:

```mermaid
flowchart TB
    subgraph "Signal Integration"
        Signal["Signal"]
        
        SignalFrame["SignalFrame"]
        ProtocolAnalyzer["ProtocolAnalyzer"]
        SignalTabController["SignalTabController"]
        FileOperator["FileOperator"]
        
        Signal <--> SignalFrame
        Signal <--> ProtocolAnalyzer
        Signal <--> FileOperator
        
        SignalFrame <--> SignalTabController
        ProtocolAnalyzer <--> SignalTabController
    end
```

- **ProtocolAnalyzer**: Uses the signal data to extract protocol messages
- **SignalFrame**: Displays the signal and provides a UI for manipulating it
- **SignalTabController**: Manages multiple SignalFrames
- **FileOperator**: Handles loading and saving signal files

These components work together to provide a seamless experience for signal analysis, from loading the signal to extracting and analyzing protocols.

Sources: [src/urh/controller/SignalTabController.py:11-268](), [src/urh/controller/widgets/SignalFrame.py:103-106](), [src/urh/util/FileOperator.py:207-208]()

## Summary

The Signal representation in URH provides a flexible and powerful framework for working with radio signals. The Signal class, backed by the IQArray, forms the core of this framework, with various UI components built on top to provide visualization and editing capabilities.

Key features include:
- Support for multiple file formats
- Configurable signal parameters
- Various editing operations
- Multiple visualization modes
- Seamless integration with protocol analysis

This structure allows URH to handle a wide range of signals and provides users with powerful tools for analyzing and manipulating them.

---

# Page: Demodulation

# Demodulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/widgets/SignalFrame.py](src/urh/controller/widgets/SignalFrame.py)
- [src/urh/signalprocessing/Encoding.py](src/urh/signalprocessing/Encoding.py)
- [src/urh/signalprocessing/Signal.py](src/urh/signalprocessing/Signal.py)
- [src/urh/util/FileOperator.py](src/urh/util/FileOperator.py)
- [src/urh/util/WSPChecksum.py](src/urh/util/WSPChecksum.py)
- [tests/data/decode.py](tests/data/decode.py)
- [tests/data/encode.py](tests/data/encode.py)
- [tests/test_encoding.py](tests/test_encoding.py)

</details>



This page documents the demodulation subsystem of Universal Radio Hacker (URH), which is responsible for extracting the original data from modulated signals. Demodulation is a critical step that comes after signal acquisition but before protocol analysis. For encoding/decoding of protocols after demodulation, see [Encoding/Decoding](#5.3).

## Overview of the Demodulation Process

In URH, demodulation converts complex IQ samples (In-phase and Quadrature components) into a stream of bits that can be interpreted as a protocol. The process involves analyzing the signal's properties according to the specified modulation scheme and extracting the embedded digital information.

```mermaid
flowchart LR
    subgraph "Signal Acquisition"
        IQ["IQ Samples"]
    end
    
    subgraph "Demodulation"
        DM["Demodulation Process"]
        NT["Noise Threshold"]
        MT["Modulation Type"]
        BPS["Bits per Symbol"]
        SP["Signal Parameters"]
    end
    
    subgraph "Protocol Analysis"
        QAD["Demodulated Data (QAD)"]
        PA["Protocol Analyzer"]
    end
    
    IQ --> DM
    NT --> DM
    MT --> DM
    BPS --> DM
    SP --> DM
    DM --> QAD
    QAD --> PA
```

Sources: [src/urh/signalprocessing/Signal.py:423-431](), [src/urh/signalprocessing/Signal.py:474-484]()

## Supported Modulation Types

URH supports four primary modulation types:

| Modulation Type | Description | When to Use |
|-----------------|-------------|------------|
| ASK/OOK | Amplitude Shift Keying / On-Off Keying | Simple devices like remote controls, doorbell systems |
| FSK | Frequency Shift Keying | Weather stations, garage door openers, car key fobs |
| PSK | Phase Shift Keying | More sophisticated devices requiring higher data rates |
| QAM | Quadrature Amplitude Modulation | Complex systems requiring high data throughput |

The modulation type is defined as a property of the Signal class and can be changed through the UI or programmatically.

Sources: [src/urh/signalprocessing/Signal.py:26](), [src/urh/signalprocessing/Signal.py:251-264]()

## Core Demodulation Implementation

The demodulation process in URH is primarily managed by the Signal class, which handles both signal data and demodulation parameters. The actual demodulation occurs when accessing the `qad` property (Quadrature Amplitude Demodulation).

```mermaid
classDiagram
    class Signal {
        +IQArray iq_array
        +array _qad
        +str modulation_type
        +int bits_per_symbol
        +float center
        +float center_spacing
        +float noise_threshold
        +float costas_loop_bandwidth
        +qad()
        +quad_demod()
        +auto_detect()
    }
    
    class SignalFrame {
        +btnAutoDetect
        +cbModulationType
        +spinBoxNoiseTreshold
        +spinBoxBitsPerSymbol
        +spinBoxCenterOffset
        +spinBoxCenterSpacing
        +refresh_protocol()
    }
    
    class "signal_functions.afp_demod" {
        +demodulate()
    }
    
    Signal --> "signal_functions.afp_demod" : calls
    SignalFrame --> Signal : controls
```

The key method responsible for demodulation is `quad_demod()`, which calls the `afp_demod` function from the Cython-based signal_functions module. This provides significant performance benefits for processing large signals.

Sources: [src/urh/signalprocessing/Signal.py:474-484]()

## Demodulation Parameters

Several parameters control the demodulation process:

### Noise Threshold

The noise threshold determines the level below which signal components are considered noise and ignored. URH can automatically detect an appropriate threshold or it can be manually adjusted.

```mermaid
flowchart TB
    subgraph "Noise Threshold Determination"
        A["Signal Magnitude"] --> B{"Above Threshold?"}
        B -->|"Yes"| C["Consider as Signal"]
        B -->|"No"| D["Consider as Noise"]
        E["Auto-detect Noise Level"] --> F["Set Threshold"]
        G["Manual Adjustment"] --> F
    end
```

Sources: [src/urh/signalprocessing/Signal.py:380-402]()

### Modulation Type and Order

The modulation type specifies the scheme used (ASK, FSK, PSK, QAM), while the order is determined by the bits per symbol. For example, with 2 bits per symbol, there are 4 possible states (2^2), resulting in 4-ASK, 4-FSK, 4-PSK (QPSK), or 4-QAM.

Sources: [src/urh/signalprocessing/Signal.py:251-264](), [src/urh/signalprocessing/Signal.py:265-278](), [src/urh/signalprocessing/Signal.py:291-294]()

### Center and Center Spacing

For amplitude-based modulations (ASK/QAM), the center parameter defines the amplitude level that separates logical states. For higher-order modulations with multiple levels, center spacing defines the distance between these levels.

Sources: [src/urh/signalprocessing/Signal.py:308-330](), [src/urh/signalprocessing/Signal.py:474-484]()

### Costas Loop Bandwidth

For phase-based modulations (PSK), the Costas loop bandwidth parameter controls the synchronization mechanism used to recover the carrier phase.

Sources: [src/urh/signalprocessing/Signal.py:347-357](), [src/urh/signalprocessing/Signal.py:474-484]()

## Automatic Parameter Detection

URH includes a powerful auto-detection feature that can estimate appropriate demodulation parameters from the signal itself:

```mermaid
sequenceDiagram
    participant User
    participant UI as "SignalFrame UI"
    participant Signal
    participant AutoInterpretation
    
    User->>UI: Click "Auto Detect"
    UI->>Signal: auto_detect()
    Signal->>AutoInterpretation: estimate(iq_array, ...)
    AutoInterpretation-->>Signal: return estimated parameters
    Signal->>Signal: Set modulation_type, center, tolerance, samples_per_symbol
    Signal-->>UI: Update UI with new parameters
    UI-->>User: Display demodulated signal
```

The auto-detection can determine:
- Modulation type
- Center value
- Tolerance
- Samples per symbol
- Noise threshold (optional)

Sources: [src/urh/signalprocessing/Signal.py:537-571](), [src/urh/controller/widgets/SignalFrame.py:226]()

## User Interface for Demodulation

The URH interface provides several controls for configuring demodulation:

1. **Modulation Type Dropdown**: Selects between ASK, FSK, PSK, and QAM.
2. **Bits per Symbol Spinner**: Sets the number of bits encoded in each symbol.
3. **Noise Threshold Slider**: Controls the level below which signal components are considered noise.
4. **Center Offset Spinner**: Sets the center value for amplitude-based demodulation.
5. **Center Spacing Spinner**: Sets the spacing between levels for higher-order modulations.
6. **Auto Detect Button**: Automatically determines appropriate parameters.
7. **Advanced Settings Button**: Opens a dialog with additional modulation-specific settings.

Sources: [src/urh/controller/widgets/SignalFrame.py:387-413](), [src/urh/controller/widgets/SignalFrame.py:149-162]()

## Signal Representation Before and After Demodulation

In URH, signals follow a specific path from raw samples to demodulated data:

```mermaid
flowchart LR
    subgraph "Raw Signal"
        IQA["IQArray"]
        IQA -->|"complex64"| IQData["Complex IQ Data"]
    end
    
    subgraph "Demodulation Process"
        DD["quad_demod() / afp_demod()"]
    end
    
    subgraph "Demodulated Signal"
        QAD["QAD (Quadrature Amplitude Demodulated)"]
        QAD -->|"float32"| REAL["Real Values"]
    end
    
    IQData --> DD
    DD --> QAD
```

The original signal is stored as complex IQ samples in an IQArray object. After demodulation, the signal is represented as real values in the _qad attribute (Quadrature Amplitude Demodulation).

For already demodulated signals (such as those loaded from WAV files), the system bypasses the demodulation process and directly uses the real part of the signal.

Sources: [src/urh/signalprocessing/Signal.py:423-431](), [src/urh/signalprocessing/Signal.py:114-185]()

## Advanced Demodulation Settings

For certain modulation types, URH provides advanced configuration options:

- **ASK/PSK Advanced Settings**: Allows configuration of the Costas loop bandwidth for PSK demodulation
- **Demodulation for Already Demodulated Signals**: Handles signals that are already demodulated (e.g., from WAV files)
- **Multi-carrier Handling**: Supports demodulation of signals with multiple carrier frequencies

Sources: [src/urh/controller/widgets/SignalFrame.py:250-252](), [src/urh/signalprocessing/Signal.py:155-156](), [src/urh/controller/widgets/SignalFrame.py:200-211]()

## Technical Implementation Details

The demodulation system in URH is implemented across several key components:

1. **Signal Class**: Core class that manages signal data and demodulation parameters
2. **IQArray Class**: Specialized array class for storing complex signal data
3. **afp_demod Function**: Cython function that performs the actual demodulation
4. **SignalFrame Class**: UI component that allows control of demodulation parameters

When a signal is loaded or captured, it is stored as an IQArray. When the demodulated data is needed (by accessing the qad property), the system checks if demodulation has already been performed. If not, it calls the quad_demod method, which in turn calls the afp_demod function with the appropriate parameters.

The demodulated data is then used for protocol analysis and visualization in the URH interface.

Sources: [src/urh/signalprocessing/Signal.py:21-664](), [src/urh/controller/widgets/SignalFrame.py:58-826]()

## Demodulation in the Signal Processing Workflow

Demodulation is a central step in URH's signal processing workflow, positioned between signal acquisition and protocol analysis:

```mermaid
flowchart LR
    subgraph "Signal Acquisition"
        direction TB
        SDR["SDR Hardware"] --> Raw["Raw IQ Data"]
        Files["Signal Files"] --> Raw
    end
    
    subgraph "Signal Processing"
        direction TB
        Raw --> Demod["Demodulation"]
        Demod --> QAD["QAD Data"]
        QAD --> BS["Bit Stream"]
    end
    
    subgraph "Protocol Analysis"
        direction TB
        BS --> PA["Protocol Analyzer"]
        PA --> MSG["Messages"]
        MSG --> Fields["Field Extraction"]
    end
    
    Signal["Signal Class"] --> Demod
    Signal --> QAD
    Signal --> BS
    
    PA --> Proto["Protocol Display/Edit"]
```

The demodulation subsystem serves as the bridge between raw radio signals and meaningful digital data, enabling all subsequent protocol analysis steps in URH.

Sources: [src/urh/signalprocessing/Signal.py:423-431](), [src/urh/controller/widgets/SignalFrame.py:697-715]()

---

# Page: Protocol Analysis

# Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/CompareFrameController.py](src/urh/controller/CompareFrameController.py)
- [src/urh/signalprocessing/Interval.py](src/urh/signalprocessing/Interval.py)
- [src/urh/signalprocessing/Message.py](src/urh/signalprocessing/Message.py)
- [src/urh/signalprocessing/ProtocolAnalyzer.py](src/urh/signalprocessing/ProtocolAnalyzer.py)
- [tests/data/constant_bits.txt](tests/data/constant_bits.txt)

</details>



Protocol Analysis in the Universal Radio Hacker (URH) is the process of examining and interpreting wireless protocol data. This page describes the core components, workflow, and features of URH's protocol analysis system. For information about signal processing before protocol analysis, see [Signal Processing](#4). For details on encoding and decoding methods, see [Encoding/Decoding](#5.3).

## Core Components

The protocol analysis system consists of several key components that work together to help analyze wireless protocols.

```mermaid
classDiagram
    class ProtocolAnalyzer {
        +messages: List[Message]
        +message_types: List[MessageType]
        +decoder: Encoding
        +signal: Signal
        +get_protocol_from_signal()
        +align_messages()
        +convert_range()
        +auto_assign_labels()
    }
    
    class Message {
        +plain_bits: array
        +pause: int
        +decoder: Encoding
        +message_type: MessageType
        +participant: Participant
        +decoded_bits()
        +plain_hex_str()
        +decoded_hex_str()
        +plain_ascii_str()
        +decoded_ascii_str()
    }
    
    class MessageType {
        +name: str
        +assigned_by_ruleset: bool
        +ruleset: MessageTypeRuleset
        +labels: List[ProtocolLabel]
    }
    
    class ProtocolLabel {
        +start: int
        +end: int
        +name: str
        +color_index: int
        +apply_decoding: bool
        +field_type: FieldType
    }
    
    class CompareFrameController {
        +proto_analyzer: ProtocolAnalyzer
        +protocol_model: ProtocolTableModel
        +message_type_table_model: MessageTypeTableModel
        +label_value_model: LabelValueTableModel
        +add_protocol_label()
        +add_message_type()
        +set_decoding()
    }
    
    ProtocolAnalyzer "1" *-- "many" Message: contains
    Message "many" --* "1" MessageType: has type
    MessageType "1" *-- "many" ProtocolLabel: contains
    CompareFrameController --> ProtocolAnalyzer: manages
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-898](), [src/urh/signalprocessing/Message.py:17-658](), [src/urh/controller/CompareFrameController.py:55-193]()

### ProtocolAnalyzer

The `ProtocolAnalyzer` class is the central component of protocol analysis in URH. It manages a collection of messages extracted from a signal and provides functions for protocol manipulation and analysis.

Key responsibilities:
- Converting raw signal data into protocol messages
- Managing message types
- Aligning messages based on patterns
- Exporting protocols to various formats
- Supporting automatic analysis

```python
# Core functionality of ProtocolAnalyzer
class ProtocolAnalyzer:
    def __init__(self, signal: Signal or None, filename=None):
        self.messages = []  # type: list[Message]
        self.signal = signal
        self.message_types = [MessageType("Default")]
        # ...
        
    def get_protocol_from_signal(self):
        # Extracts messages from signal data
        # ...
        
    def align_messages(self, pattern: str, view_type: int, use_decoded=True):
        # Aligns messages based on a common pattern
        # ...
        
    def auto_assign_labels(self):
        # Automatically assigns labels based on pattern recognition
        # ...
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-65](), [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/signalprocessing/ProtocolAnalyzer.py:579-598](), [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840]()

### Message

The `Message` class represents a single line of a protocol (a discrete communication unit). It stores the binary content, pause information, and provides methods to interpret the data in different formats.

Key features:
- Stores raw bits and metadata
- Provides multiple views (binary, hex, ASCII)
- Supports decoding and encoding operations
- Manages message-specific labels
- Handles conversion between different views

```python
class Message:
    def __init__(self, plain_bits, pause: int, message_type: MessageType, ...):
        self.__plain_bits = array.array("B", plain_bits)
        self.pause = pause
        self.message_type = message_type
        self.__decoder = decoder if decoder else Encoding(["Non Return To Zero (NRZ)"])
        # ...
        
    @property
    def decoded_bits(self):
        # Returns the decoded version of the message
        # ...
        
    @property
    def plain_hex_str(self):
        # Returns hexadecimal representation
        # ...
        
    @property
    def decoded_ascii_str(self):
        # Returns ASCII representation of decoded bits
        # ...
```

Sources: [src/urh/signalprocessing/Message.py:17-66](), [src/urh/signalprocessing/Message.py:115-131](), [src/urh/signalprocessing/Message.py:259-350]()

### Protocol Labels

Protocol labels allow users to mark and categorize specific portions of messages. A label defines a range within a message and assigns meaning to it.

Key aspects:
- Define name, color, and field type
- Specify start and end positions in bits
- Can be applied across multiple messages
- Support special handling during decoding
- Used to visualize protocol structure

## Protocol Analysis Workflow

The following diagram illustrates the typical workflow for protocol analysis in URH:

```mermaid
flowchart TD
    subgraph "Signal Acquisition"
        A["Raw Signal"] --> B["Demodulated Signal"]
        B --> C["Bits with Pauses"]
    end
    
    subgraph "Protocol Extraction"
        C --> D["ProtocolAnalyzer.get_protocol_from_signal()"]
        D --> E["Messages Collection"]
    end
    
    subgraph "Protocol Analysis"
        E --> F["Message Viewing"]
        E --> G["Message Decoding"]
        E --> H["Field Labeling"]
        E --> I["Message Type Assignment"]
        
        F --> J["Binary/Hex/ASCII Views"]
        G --> K["Apply Encoding Schemes"]
        H --> L["Create Protocol Labels"]
        I --> M["Create Message Types"]
        
        L --> N["Label Analysis"]
        M --> O["Type-based Analysis"]
    end
    
    subgraph "Advanced Analysis"
        N --> P["Automatic Field Detection"]
        O --> Q["Protocol Structure Inference"]
        E --> R["Message Alignment"]
    end
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/controller/CompareFrameController.py:695-772]()

### Signal to Protocol Conversion

The process of converting a signal to a protocol involves:

1. Extracting pulses from the demodulated signal
2. Converting pulses to bits based on the modulation scheme
3. Identifying message boundaries based on pauses
4. Creating Message objects with the extracted bits
5. Organizing messages into a cohesive protocol

This is primarily handled by `ProtocolAnalyzer.get_protocol_from_signal()`.

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/signalprocessing/ProtocolAnalyzer.py:290-322](), [src/urh/signalprocessing/ProtocolAnalyzer.py:323-414]()

### Message Representation

Messages in URH can be viewed in multiple formats:

| View | Description | Example |
|------|-------------|---------|
| Binary | Raw bits | `1010101001100111` |
| Hexadecimal | Hex representation | `A9C7` |
| ASCII | Text representation | `©Ç` |

Messages can be viewed in their plain form or after decoding. The decoding process applies an encoding scheme (such as NRZ, Manchester, etc.) to interpret the bits.

Sources: [src/urh/signalprocessing/Message.py:316-350](), [src/urh/signalprocessing/ProtocolAnalyzer.py:161-220]()

### Protocol Labeling

```mermaid
flowchart TD
    A["Select Message Range"] --> B["Create Protocol Label"]
    B --> C["Assign Name & Type"]
    C --> D["Apply to Message Type"]
    
    subgraph "Add Label to Protocol"
        E["CompareFrameController.add_protocol_label()"]
        F["MessageType.add_protocol_label()"]
    end
    
    B --> E
    E --> F
    
    G["Message View"] --> H["Show Labeled Fields"]
    I["Label Value Table"] --> J["Analyze Field Values"]
    
    D --> G
    D --> I
```

Protocol labeling is a crucial part of protocol analysis in URH. It allows users to mark specific parts of messages to identify protocol fields like:

- Headers
- Addresses (source, destination)
- Commands/data
- Checksums/CRCs
- Synchronization sequences

Labels are stored in MessageTypes, allowing them to be applied to multiple messages with the same structure.

Sources: [src/urh/controller/CompareFrameController.py:619-659](), [src/urh/signalprocessing/Message.py:459-657]()

## UI Components

The Protocol Analysis UI is mainly handled by the `CompareFrameController` and consists of several key components:

```mermaid
classDiagram
    class CompareFrameController {
        +ui: Ui_TabAnalysis
        +proto_analyzer: ProtocolAnalyzer
        +protocol_model: ProtocolTableModel
        +message_type_table_model: MessageTypeTableModel
        +label_value_model: LabelValueTableModel
        +proto_tree_model: ProtocolTreeModel
    }
    
    class ProtocolTableModel {
        +protocol: ProtocolAnalyzer
        +display messages
        +handle selection
    }
    
    class MessageTypeTableModel {
        +message_types: List[MessageType]
        +display message types
    }
    
    class LabelValueTableModel {
        +protocol: ProtocolAnalyzer
        +display label values
    }
    
    class ProtocolTreeModel {
        +groups: List[ProtocolGroup]
        +display protocol hierarchy
    }
    
    CompareFrameController --> ProtocolTableModel: uses
    CompareFrameController --> MessageTypeTableModel: uses
    CompareFrameController --> LabelValueTableModel: uses
    CompareFrameController --> ProtocolTreeModel: uses
```

Sources: [src/urh/controller/CompareFrameController.py:55-193](), [src/urh/controller/CompareFrameController.py:297-428]()

### Protocol Table View

The central component is the Protocol Table View, which displays messages in a table format:
- Rows represent individual messages
- Columns represent bit positions
- Messages can be viewed in binary, hex, or ASCII
- Labels are highlighted with colors
- Messages can be filtered, searched, and aligned

### Message Type Management

Message types allow grouping similar messages together. The UI provides tools to:
- Create new message types
- Assign messages to message types
- Edit message type labels
- Configure automatic message type assignment rules

### Label Value Analysis

The Label Value Table displays the values of labeled fields across all messages:
- Shows field name, value, and occurrences
- Allows analyzing field distributions
- Helps identify patterns in the protocol
- Supports editing label properties

Sources: [src/urh/controller/CompareFrameController.py:136-158](), [src/urh/controller/CompareFrameController.py:815-857](), [src/urh/controller/CompareFrameController.py:661-673]()

## Advanced Features

### Message Alignment

The message alignment feature helps identify patterns across messages by aligning them based on a common sequence:

```python
def align_messages(self, pattern: str, view_type: int, use_decoded=True):
    # Convert pattern to bits based on view type
    if view_type == 0:
        bit_pattern = pattern
    elif view_type == 1:
        bit_pattern = "".join(map(str, urh_util.hex2bit(pattern)))
    elif view_type == 2:
        bit_pattern = "".join(map(str, urh_util.ascii2bit(pattern)))
    
    # Find pattern in each message
    indices = [msg.decoded_bits_str.find(bit_pattern) if use_decoded
               else msg.plain_bits_str.find(bit_pattern) for msg in self.messages]
    
    # Set alignment offset for each message
    max_index = max(indices)
    for i, msg in enumerate(self.messages):
        msg.alignment_offset = 0 if indices[i] == -1 else max_index - indices[i]
```

This feature makes it easier to:
- Compare similar messages
- Identify protocol fields
- Spot variations in messages
- Analyze protocol structure

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:579-598](), [src/urh/controller/CompareFrameController.py:935-970]()

### Automatic Analysis

URH includes automatic protocol analysis features to help identify:

1. **Field Types**: Analyzes patterns to identify field types (addresses, commands, etc.)
2. **Protocol Structure**: Infers the overall structure of the protocol
3. **Message Types**: Categorizes messages into types based on structural similarities

The automatic analysis is implemented through:
- Pattern recognition algorithms
- Statistical analysis of field values
- Comparison of message structures

```python
def auto_assign_labels(self):
    from urh.awre.FormatFinder import FormatFinder
    format_finder = FormatFinder(self.messages)
    format_finder.run(max_iterations=10)
    
    self.message_types[:] = format_finder.message_types
    for msg_type, indices in format_finder.existing_message_types.items():
        for i in indices:
            self.messages[i].message_type = msg_type
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840](), [src/urh/controller/CompareFrameController.py:373-388]()

### Import and Export

URH supports importing and exporting protocols in various formats:

| Format | Description |
|--------|-------------|
| URH Native (.proto) | XML-based format storing all protocol information |
| Binary (.bin) | Raw binary data |
| Plain text | Text representation of bits |
| PCAP/PCAPNG | Network capture format compatible with Wireshark |

This enables:
- Saving analysis work for later
- Sharing protocols with others
- Integration with other analysis tools
- Testing with actual devices

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:655-729](), [src/urh/signalprocessing/ProtocolAnalyzer.py:798-811]()

## Protocol Analysis in Practice

A typical protocol analysis workflow in URH involves:

1. **Signal Demodulation**: Convert RF signal to bits
2. **Protocol Interpretation**: Group bits into messages
3. **Pattern Identification**: Look for repeating sequences
4. **Field Labeling**: Mark important parts of the protocol
5. **Message Type Creation**: Group similar messages
6. **Decoding Application**: Apply appropriate decoding schemes
7. **Protocol Understanding**: Analyze the complete protocol structure

This process transforms raw radio signals into a structured, understandable protocol representation that can be used for further analysis, development, or documentation.

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-44](), [src/urh/controller/CompareFrameController.py:63-77]()

---

# Page: Message Types and Labels

# Message Types and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/models/LabelValueTableModel.py](src/urh/models/LabelValueTableModel.py)
- [src/urh/models/PLabelTableModel.py](src/urh/models/PLabelTableModel.py)
- [src/urh/signalprocessing/ChecksumLabel.py](src/urh/signalprocessing/ChecksumLabel.py)
- [src/urh/signalprocessing/FieldType.py](src/urh/signalprocessing/FieldType.py)
- [src/urh/signalprocessing/Interval.py](src/urh/signalprocessing/Interval.py)
- [src/urh/signalprocessing/Message.py](src/urh/signalprocessing/Message.py)
- [src/urh/signalprocessing/MessageType.py](src/urh/signalprocessing/MessageType.py)
- [src/urh/signalprocessing/ProtocoLabel.py](src/urh/signalprocessing/ProtocoLabel.py)
- [src/urh/signalprocessing/ProtocolAnalyzer.py](src/urh/signalprocessing/ProtocolAnalyzer.py)
- [src/urh/ui/views/LabelValueTableView.py](src/urh/ui/views/LabelValueTableView.py)
- [src/urh/ui/views/ProtocolTableView.py](src/urh/ui/views/ProtocolTableView.py)
- [tests/data/constant_bits.txt](tests/data/constant_bits.txt)

</details>



## Purpose and Scope

This document explains the message type and label systems in URH. These components provide a way to structure and interpret the raw bits of captured signals into meaningful protocol fields. The document covers how message types organize protocol structure, how labels define specific fields within messages, and how to work with these concepts in the URH interface.

For information on automatic protocol field inference, see [Automatic Analysis](#5.2). For information on encoding and decoding systems, see [Encoding/Decoding](#5.3).

## Core Concepts

### Message Types and Labels: Overview

Message Types and Labels are foundational to protocol analysis in URH. They work together to help you understand and work with wireless protocol data:

- **Message Type**: Defines the structure of a protocol - a collection of labels that provide a template for interpreting messages
- **Protocol Label**: Defines a specific field within a message (like an address, command, or checksum) by marking a range of bits and giving them semantic meaning

### Class Relationship Diagram

```mermaid
classDiagram
    ProtocolAnalyzer "1" --> "*" Message : contains
    Message "1" --> "1" MessageType : references
    MessageType "1" --> "*" ProtocolLabel : contains
    ProtocolLabel "*" --> "0..1" FieldType : has
    ChecksumLabel --|> ProtocolLabel : extends
    
    class ProtocolAnalyzer {
        +messages: List[Message]
        +message_types: List[MessageType]
        +default_message_type: MessageType
    }
    
    class Message {
        +plain_bits: array
        +decoded_bits: array
        +message_type: MessageType
        +decoder: Encoding
    }
    
    class MessageType {
        +name: string
        +show: bool
        +id: string
        +add_protocol_label()
        +remove()
    }
    
    class ProtocolLabel {
        +name: string
        +start: int
        +end: int
        +color_index: int
        +display_format_index: int
        +field_type: FieldType
    }
    
    class FieldType {
        +caption: string
        +function: Function
        +display_format_index: int
    }
    
    class ChecksumLabel {
        +data_ranges: list
        +checksum: GenericCRC
        +calculate_checksum()
    }
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:36-818](), [src/urh/signalprocessing/Message.py:17-657](), [src/urh/signalprocessing/MessageType.py:16-319](), [src/urh/signalprocessing/ProtocoLabel.py:11-295](), [src/urh/signalprocessing/FieldType.py:8-138](), [src/urh/signalprocessing/ChecksumLabel.py:12-157]()

## Message Types

A MessageType defines the overall structure of a protocol by containing a collection of labels. Each label within a message type defines one field of the protocol.

Key characteristics of MessageType:
- It's implemented as a subclass of Python's list, where each item is a ProtocolLabel
- Each message can reference a message type
- Multiple messages can share the same message type
- URH includes a default message type named "Default"
- Message types are identified by a unique ID

```python
# MessageType core functionality
class MessageType(list):
    def __init__(self, name: str, iterable=None, id=None, ruleset=None):
        # ...
        
    def add_protocol_label(self, start: int, end: int, name=None, color_ind=None, 
                          auto_created=False, type: FieldType = None) -> ProtocolLabel:
        # Creates a new protocol label and adds it to this message type
        
    def change_field_type_of_label(self, label: ProtocolLabel, field_type: FieldType):
        # Changes the field type of a label, potentially converting it to a ChecksumLabel
```

Sources: [src/urh/signalprocessing/MessageType.py:16-319]()

## Protocol Labels

Protocol Labels define specific fields within a message by marking a range of bits with semantic meaning. For example, a label might identify an address field, command code, or checksum.

### Label Properties

Each ProtocolLabel has the following key properties:

| Property | Description |
|----------|-------------|
| name | Descriptive name of the field |
| start | Starting bit position in the message |
| end | Ending bit position (exclusive) |
| color_index | Color used for display in the UI |
| field_type | Semantic type of the field (address, checksum, etc.) |
| display_format_index | How to display the field (Bit, Hex, ASCII, etc.) |
| display_bit_order_index | Bit ordering (MSB, LSB, LSD) |
| display_endianness | Byte order (big or little endian) |

Sources: [src/urh/signalprocessing/ProtocoLabel.py:11-155]()

### How Labels Map to Message Bits

Labels define bit ranges within a message's `plain_bits` or `decoded_bits` array. The following diagram illustrates how labels map to specific sections of a message:

```mermaid
graph TD
    subgraph "Message Bit Structure"
        direction LR
        Bits["Message.plain_bits = [1,0,1,0,1,0,1,0,1,0,1,1,0,0,1,1,1,1,1,1,0,1,1,0]"]
    end
    
    subgraph "Protocol Labels in MessageType"
        direction TB
        Label1["Preamble Label (start=0, end=8)"]
        Label2["Address Label (start=8, end=16)"]
        Label3["Command Label (start=16, end=24)"]
    end
    
    Label1 -->|"defines"| Bits
    Label2 -->|"defines"| Bits
    Label3 -->|"defines"| Bits
```

Sources: [src/urh/signalprocessing/Message.py:645-657](), [src/urh/signalprocessing/ProtocoLabel.py:105-106]()

## Field Types

Each label can be associated with a FieldType, which adds semantic meaning to the label. Field types are predefined categories like preamble, address, or checksum.

### Available Field Types

URH provides predefined field type functions:

| Function | Description |
|----------|-------------|
| PREAMBLE | Protocol preamble sequence |
| SYNC | Synchronization sequence |
| LENGTH | Length field indicating message size |
| SRC_ADDRESS | Source address of the message |
| DST_ADDRESS | Destination address of the message |
| SEQUENCE_NUMBER | Message sequence number |
| TYPE | Message type indicator |
| DATA | Actual data payload |
| CHECKSUM | Checksum or CRC for message integrity |
| CUSTOM | Custom user-defined function |

Field types influence the display and behavior of labels. For example, a checksum field type automatically converts a ProtocolLabel to a specialized ChecksumLabel.

Sources: [src/urh/signalprocessing/FieldType.py:11-22](), [src/urh/signalprocessing/MessageType.py:246-265]()

## Display Formats and Bit Orders

Labels can be displayed in different formats and bit orders to facilitate interpretation.

### Display Formats

URH supports the following display formats for label values:

| Format | Description |
|--------|-------------|
| Bit | Raw binary representation (e.g., "10110010") |
| Hex | Hexadecimal representation (e.g., "B2") |
| ASCII | ASCII character representation |
| Decimal | Decimal number representation |
| BCD | Binary-coded decimal representation |

Sources: [src/urh/signalprocessing/ProtocoLabel.py:18]()

### Bit Orders

In addition to display formats, you can configure how bits are ordered:

| Bit Order | Description |
|-----------|-------------|
| MSB | Most Significant Bit first (default) |
| LSB | Least Significant Bit first |
| LSD | Least Significant Digit first |

Combined with endianness (big or little), these options allow precise control over how data is interpreted and displayed.

Sources: [src/urh/signalprocessing/ProtocoLabel.py:20](), [src/urh/signalprocessing/ProtocoLabel.py:152-177]()

## Special Label Types: ChecksumLabel

ChecksumLabel is a specialized type of ProtocolLabel for working with checksums and CRCs. It provides additional functionality for calculating and verifying checksums.

Key features of ChecksumLabel:
- Defines data ranges to include in checksum calculation
- Supports different checksum algorithms
- Can automatically verify if a checksum is correct
- Highlights correct/incorrect checksums in the UI

```mermaid
graph TD
    subgraph "Message"
        direction LR
        Payload["Payload Data"]
        CRC["CRC Field"]
    end
    
    subgraph "ChecksumLabel"
        direction TB
        DataRanges["data_ranges = [[0, crc_start]]"]
        ChecksumAlgorithm["checksum = GenericCRC/WSPChecksum"]
        CalcMethod["calculate_checksum_for_message()"]
    end
    
    DataRanges -->|"defines source data"| Payload
    ChecksumAlgorithm -->|"algorithm"| CalcMethod
    CalcMethod -->|"calculates expected value"| CRC
```

Sources: [src/urh/signalprocessing/ChecksumLabel.py:12-157](), [src/urh/models/LabelValueTableModel.py:130-136]()

## Working with Message Types and Labels in the UI

URH provides several UI components for working with message types and labels.

### Creating and Managing Labels

The workflow for creating and working with labels involves several components:

```mermaid
sequenceDiagram
    participant User
    participant TableView as ProtocolTableView
    participant LabelView as LabelValueTableView
    participant MessageType
    participant Label as ProtocolLabel
    
    User->>TableView: Select message
    TableView->>LabelView: Update selected message
    User->>LabelView: Add new label (start, end, name)
    LabelView->>MessageType: add_protocol_label()
    MessageType->>Label: Create new label
    MessageType->>MessageType: Append to list
    LabelView->>User: Display updated labels
    User->>LabelView: Configure display format
    LabelView->>Label: Update display settings
    User->>LabelView: Set field type
    LabelView->>MessageType: change_field_type_of_label()
    alt Field type is CHECKSUM
        MessageType->>MessageType: Convert to ChecksumLabel
    else
        MessageType->>Label: Update field_type
    end
```

Sources: [src/urh/ui/views/LabelValueTableView.py:14-115](), [src/urh/models/LabelValueTableModel.py:14-212](), [src/urh/models/PLabelTableModel.py:9-155]()

### UI Components

The main UI components for working with message types and labels include:

1. **ProtocolTableView**: Displays the list of messages with their data
   - Allows selecting message types from context menu
   - Provides options to create new message types
   
2. **LabelValueTableView**: Shows the labels for the selected message
   - Displays label names, colors, and values
   - Provides interfaces to edit labels and their properties
   - Shows checksum verification status

Sources: [src/urh/ui/views/ProtocolTableView.py:13-316](), [src/urh/ui/views/LabelValueTableView.py:14-115]()

## Example Workflow: Creating and Using Labels

The typical workflow for using message types and labels in URH:

1. **Capture or import signals** and demodulate them to get binary data
2. **Assign message type** to a message (or use the default)
3. **Create labels** by selecting bit ranges and naming them
4. **Configure each label** with:
   - Appropriate display format (Bit, Hex, ASCII, etc.)
   - Bit order and endianness settings
   - Field type for semantic meaning
5. **Apply message type to similar messages** to reuse the label structure
6. **Use labels for protocol analysis**, including:
   - Identifying protocol structure
   - Verifying checksums
   - Preparing message generation

Sources: [src/urh/signalprocessing/Message.py:645-657](), [src/urh/ui/views/ProtocolTableView.py:101-124]()

## Conclusion

Message Types and Labels form the core of protocol analysis in URH. They transform raw binary data into structured, meaningful information that helps you understand and work with wireless protocols. By properly labeling protocol fields and configuring their display settings, you can quickly interpret and manipulate protocol messages.

---

# Page: Automatic Analysis

# Automatic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/awre/FormatFinder.py](src/urh/awre/FormatFinder.py)
- [src/urh/signalprocessing/Interval.py](src/urh/signalprocessing/Interval.py)
- [src/urh/signalprocessing/Message.py](src/urh/signalprocessing/Message.py)
- [src/urh/signalprocessing/ProtocolAnalyzer.py](src/urh/signalprocessing/ProtocolAnalyzer.py)
- [tests/data/constant_bits.txt](tests/data/constant_bits.txt)
- [tests/data/enocean_bits.txt](tests/data/enocean_bits.txt)

</details>



The Automatic Analysis system in Universal Radio Hacker (URH) provides capabilities for automatically identifying and labeling protocol fields in wireless messages. This feature enables users to quickly analyze unknown protocols by automatically detecting common field structures such as addresses, checksums, sequence numbers, and length fields without manual intervention.

For information about manually creating message types and labels, see [Message Types and Labels](#5.1).

## System Overview

The Automatic Analysis system employs pattern recognition and heuristic algorithms to identify recurring structures across multiple messages of a protocol. It works by analyzing bit patterns and relationships between messages to infer the protocol's structure.

```mermaid
flowchart TD
    subgraph "Input"
        Messages["Decoded Messages"]
    end
    
    subgraph "Automatic Analysis"
        direction TB
        FormatFinder["FormatFinder"]
        Preprocessor["Preprocessor"]
        Engines["Field Detection Engines"]
        
        FormatFinder --> Preprocessor
        Preprocessor --> FormatFinder
        FormatFinder --> Engines
        Engines --> FormatFinder
    end
    
    subgraph "Output"
        MessageTypes["Message Types with Labels"]
    end
    
    Messages --> FormatFinder
    FormatFinder --> MessageTypes
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840](), [src/urh/awre/FormatFinder.py:28-44]()

## The Format Finding Process

The automatic analysis process consists of several stages:

1. **Initialization**: The system takes decoded messages as input and prepares them for analysis
2. **Preprocessing**: Identification of potential preamble and synchronization sequences
3. **Iterative Field Detection**: Multiple engines analyze the data to detect specific field types
4. **Message Type Classification**: Messages are classified into different message types based on detected field patterns
5. **Label Assignment**: Detected fields are converted to protocol labels and assigned to appropriate message types

```mermaid
sequenceDiagram
    participant PA as "ProtocolAnalyzer"
    participant FF as "FormatFinder"
    participant PP as "Preprocessor"
    participant Engines as "Field Detection Engines"
    
    PA->>FF: Create with messages
    FF->>PP: Preprocess data
    PP-->>FF: Return preamble/sync info
    
    loop Until no new fields found
        FF->>Engines: Find fields for each message type
        Engines-->>FF: Return detected fields
        FF->>FF: Resolve conflicts
        FF->>FF: Create/update message types
    end
    
    FF-->>PA: Return message types with labels
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840](), [src/urh/awre/FormatFinder.py:266-279]()

### Preprocessing

Before field detection, the system preprocesses the message data to identify potential preamble and synchronization sequences that precede the actual data fields. This step is important as many protocols use specific bit patterns to mark the beginning of messages.

Sources: [src/urh/awre/FormatFinder.py:47-84]()

### Field Detection Engines

The FormatFinder employs specialized detection engines, each targeting a specific field type:

```mermaid
classDiagram
    class FormatFinder {
        +perform_iteration()
        +run()
        +create_common_range_containers()
        +handle_overlapping_conflict()
    }
    
    class AddressEngine {
        +find()
    }
    
    class LengthEngine {
        +find()
    }
    
    class SequenceNumberEngine {
        +find()
    }
    
    class ChecksumEngine {
        +find()
    }
    
    FormatFinder --> AddressEngine: uses
    FormatFinder --> LengthEngine: uses
    FormatFinder --> SequenceNumberEngine: uses
    FormatFinder --> ChecksumEngine: uses
    
    class CommonRange {
        +field_type
        +bit_start
        +bit_end
        +message_indices
        +overlaps_with()
    }
    
    AddressEngine --> CommonRange: creates
    LengthEngine --> CommonRange: creates
    SequenceNumberEngine --> CommonRange: creates
    ChecksumEngine --> CommonRange: creates
```

Sources: [src/urh/awre/FormatFinder.py:132-178]()

#### Address Engine

Detects source and destination address fields by analyzing patterns in messages between participants. It can also leverage known participant addresses to improve detection accuracy.

Sources: [src/urh/awre/FormatFinder.py:141-158]()

#### Length Engine

Identifies length fields that indicate the size of the message or specific sections within it.

Sources: [src/urh/awre/FormatFinder.py:134-139]()

#### Sequence Number Engine

Detects incrementing or related values across messages that likely represent sequence numbers.

Sources: [src/urh/awre/FormatFinder.py:161-169]()

#### Checksum Engine

Identifies checksum or CRC fields by analyzing whether certain portions of the message validate against potential checksum algorithms.

Sources: [src/urh/awre/FormatFinder.py:170-178]()

### Message Type Classification

The system can automatically classify messages into different message types based on their detected field structures. When messages have significantly different field patterns, new message types are created to categorize them appropriately.

```mermaid
flowchart TD
    Messages["Analyzed Messages"] --> FormatFinder
    
    FormatFinder --> CommonRanges["Detected Fields\n(CommonRanges)"]
    
    CommonRanges --> Containers["Group Fields\ninto Containers"]
    
    Containers --> ConflictCheck{"Handle\nOverlapping\nFields"}
    
    ConflictCheck --> |"Single Container"| UpdateType["Update Existing\nMessage Type"]
    ConflictCheck --> |"Multiple Containers"| CreateTypes["Create New\nMessage Types"]
    
    UpdateType --> AssignMessages["Assign Messages\nto Message Types"]
    CreateTypes --> AssignMessages
```

Sources: [src/urh/awre/FormatFinder.py:245-262](), [src/urh/awre/FormatFinder.py:368-411]()

## Algorithm Details

### Field Inference Logic

Fields are inferred through an iterative process:

1. For each message type, the system applies all relevant engines to find potential fields
2. Detected fields are represented as `CommonRange` objects with information about their type, position, and the messages they appear in
3. Overlapping fields are resolved through conflict resolution mechanisms
4. Fields are grouped into containers representing consistent message structures
5. If multiple distinct structures are found, new message types are created

Sources: [src/urh/awre/FormatFinder.py:112-188](), [src/urh/awre/FormatFinder.py:190-264]()

### Conflict Resolution

When multiple fields overlap (occupy the same bit positions), the system resolves conflicts using these strategies:

1. Choose the field with the highest confidence score
2. When multiple overlapping fields exist, select the combination that maximizes the overall score
3. For small overlaps, adjust the field boundaries to eliminate the conflict

```mermaid
flowchart TD
    Ranges["Detected Fields\n(CommonRanges)"] --> Partition["Partition into\nOverlapping Groups"]
    
    Partition --> loop["For Each Partition"]
    
    loop --> GenerateSolutions["Generate Possible\nNon-overlapping\nField Combinations"]
    
    GenerateSolutions --> ScoreSort["Score and Sort\nSolutions"]
    
    ScoreSort --> SelectBest["Select Best Solution\nBased on:\n- Score\n- Length\n- Field Types"]
    
    SelectBest --> Result["Final Field\nCombination"]
```

Sources: [src/urh/awre/FormatFinder.py:413-502]()

## Usage and Integration

The Automatic Analysis system is integrated into the Protocol Analyzer component of URH. Users can trigger automatic field inference through the following methods:

1. From the ProtocolAnalyzer class:

```python
# Automatically assign labels to detected fields
protocol_analyzer.auto_assign_labels()
```

2. The FormatFinder can also be used directly:

```python
# Create a FormatFinder instance with messages
format_finder = FormatFinder(messages)

# Run the format finding algorithm (max_iterations controls the maximum number of passes)
format_finder.run(max_iterations=10)

# Access the detected message types
message_types = format_finder.message_types
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:830-840](), [src/urh/awre/FormatFinder.py:266-279]()

## Data Structures

The key data structures used in the Automatic Analysis system are:

### CommonRange

Represents a detected field in a protocol, containing:
- Field type (e.g., "source address", "checksum", "length")
- Start and end bit positions
- Message indices where the field appears
- Additional field-specific properties (e.g., checksum algorithm for checksum fields)

### CommonRangeContainer

Groups compatible CommonRanges that form a consistent message structure, used to determine message types.

### MessageType

Contains the field structure for a group of similar messages, including all the protocol labels that define the message format.

```mermaid
classDiagram
    class CommonRange {
        +field_type: str
        +bit_start: int
        +bit_end: int
        +message_indices: set
        +byte_order: str
        +score: float
        +overlaps_with(CommonRange): bool
    }
    
    class CommonRangeContainer {
        +ranges: list~CommonRange~
        +message_indices: set
        +has_same_ranges(list): bool
        +has_same_ranges_as_container(Container): bool
    }
    
    class MessageType {
        +name: str
        +id: str
        +assigned_by_ruleset: bool
        +protocol_labels: list~ProtocolLabel~
        +add_protocol_label(): ProtocolLabel
    }
    
    class ProtocolLabel {
        +name: str
        +start: int
        +end: int
        +color_index: int
        +auto_created: bool
        +type: FieldType
    }
    
    CommonRangeContainer o-- CommonRange: contains
    MessageType o-- ProtocolLabel: contains
    CommonRange --> ProtocolLabel: converted to
    CommonRangeContainer --> MessageType: defines
```

Sources: [src/urh/awre/FormatFinder.py:7-13](), [src/urh/signalprocessing/Message.py:17-44](), [src/urh/signalprocessing/MessageType.py]()

## Example Analysis

When analyzing an EnOcean protocol, the system might automatically detect the following fields:

| Field Type | Start Bit | End Bit | Description |
|------------|-----------|---------|-------------|
| Preamble | 0 | 10 | Initial synchronization pattern "1010101010" |
| Sync | 10 | 20 | Synchronization field |
| Length | 20 | 28 | Message length field |
| Source Address | 28 | 36 | Sender address |
| Destination Address | 36 | 44 | Recipient address |
| Sequence Number | 44 | 48 | Message sequence counter |
| Data | 48 | 56 | Payload data |
| Checksum | 56 | 64 | Message integrity check |

The system will automatically group messages with similar structures into the same message type and create appropriate labels for each field.

Sources: [tests/data/enocean_bits.txt:1-12]()

## Limitations

While the Automatic Analysis system is powerful, it has some limitations:

1. Field detection accuracy depends on the number and variety of messages available for analysis
2. Highly variable or complex field structures may not be correctly identified
3. Custom or unusual encoding methods might interfere with field detection
4. The system works best with protocols that follow common design patterns

For complex protocols, automatic analysis should be used as a starting point, followed by manual refinement of the detected fields.

---

# Page: Encoding/Decoding

# Encoding/Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/signalprocessing/Encoding.py](src/urh/signalprocessing/Encoding.py)
- [src/urh/signalprocessing/Interval.py](src/urh/signalprocessing/Interval.py)
- [src/urh/signalprocessing/Message.py](src/urh/signalprocessing/Message.py)
- [src/urh/signalprocessing/ProtocolAnalyzer.py](src/urh/signalprocessing/ProtocolAnalyzer.py)
- [src/urh/util/WSPChecksum.py](src/urh/util/WSPChecksum.py)
- [tests/data/constant_bits.txt](tests/data/constant_bits.txt)
- [tests/data/decode.py](tests/data/decode.py)
- [tests/data/encode.py](tests/data/encode.py)
- [tests/test_encoding.py](tests/test_encoding.py)

</details>



The encoding and decoding system in Universal Radio Hacker (URH) provides mechanisms to convert between different representations of digital signals. This page documents the architecture and usage of these systems, which are essential for proper interpretation of wireless protocols.

For information about message types and protocol labels, see [Message Types and Labels](#5.1). For automatic protocol field inference, see [Automatic Analysis](#5.2).

## Overview of Encoding/Decoding Architecture

URH implements a flexible encoding/decoding framework that supports various encoding schemes commonly used in wireless protocols. The system allows for:

1. Decoding raw bits to interpret protocol messages
2. Encoding bits for signal generation and transmission
3. Chaining multiple encoding operations
4. Applying different encodings to different parts of a message

The core encoding/decoding functionality is implemented in the `Encoding` class, which is used by both the `Message` and `ProtocolAnalyzer` classes.

```mermaid
flowchart TD
    subgraph "Encoding Framework"
        Encoding["Encoding Class"]
        EncodingMethods["Encoding Methods:
        - NRZ
        - Manchester
        - Differential
        - etc."]
        
        Encoding --> EncodingMethods
    end
    
    subgraph "Message Processing"
        Message["Message Class"]
        ProtocolAnalyzer["ProtocolAnalyzer Class"]
        
        Message --> |"uses"| Encoding
        ProtocolAnalyzer --> |"uses"| Encoding
        ProtocolAnalyzer --> |"contains"| Message
    end
    
    subgraph "User Interface"
        AnalysisView["Analysis View"]
        GeneratorView["Generator View"]
        
        AnalysisView --> |"displays decoded"| Message
        GeneratorView --> |"encodes"| Message
    end
```

Sources: [src/urh/signalprocessing/Encoding.py](), [src/urh/signalprocessing/Message.py](), [src/urh/signalprocessing/ProtocolAnalyzer.py]()

## The Encoding Class

The `Encoding` class is the core component that implements various encoding and decoding methods. It's designed to support a chain of encoding operations that can be applied sequentially.

```mermaid
classDiagram
    class Encoding {
        +str name
        +list chain
        +ErrorState enum
        +set_chain(names)
        +get_chain()
        +code(decoding, inputbits)
        +encode(bits)
        +decode(bits)
        +analyze(bits)
        +code_invert(decoding, inpt)
        +code_differential(decoding, inpt)
        +code_edge(decoding, inpt)
        +code_substitution(decoding, inpt)
        +code_external(decoding, inpt)
        +code_enocean(decoding, inpt)
        +code_data_whitening(decoding, inpt)
        +code_lsb_first(decoding, inpt)
        +code_redundancy(decoding, inpt)
        +code_cut(decoding, inpt)
        +code_morse(decoding, inpt)
        +code_carrier(decoding, inpt)
    }
```

Sources: [src/urh/signalprocessing/Encoding.py:10-389]()

### Encoding Chain

The `Encoding` class uses a chain of encoding operations that are applied sequentially. The chain can include any of the supported encoding methods, and they are processed in order during encoding, and in reverse order during decoding.

```mermaid
flowchart LR
    subgraph "Encoding Chain Example"
        direction LR
        Bits["Raw Bits"] --> NRZ["NRZ Encoding"] 
        NRZ --> Differential["Differential Encoding"]
        Differential --> Manchester["Manchester Encoding"]
        Manchester --> DataWhitening["Data Whitening"]
        DataWhitening --> EncodedBits["Encoded Bits"]
    end
```

Sources: [src/urh/signalprocessing/Encoding.py:26-96](), [src/urh/signalprocessing/Encoding.py:120-233]()

## Supported Encoding Methods

The `Encoding` class implements several encoding methods commonly used in wireless protocols:

### Non-Return-to-Zero (NRZ)

The default encoding in URH. This represents a logical 1 as a high signal and a logical 0 as a low signal.

### Differential Encoding

In differential encoding, a change in level represents a logical 1, while no change represents a logical 0.

```mermaid
flowchart LR
    subgraph "Differential Encoding"
        direction LR
        Original["Original: 1 0 1 1 0"] --> Differential["Differential: 1 1 0 1 1"]
    end
```

Sources: [src/urh/signalprocessing/Encoding.py:600-625]()

### Manchester Encoding (Edge)

Manchester encoding is implemented as the "Edge" method in URH. It represents a logical 0 as a high-to-low transition and a logical 1 as a low-to-high transition.

Sources: [src/urh/signalprocessing/Encoding.py:627-646]()

### Data Whitening

Data whitening applies an XOR operation with a pseudorandom sequence derived from a Linear Feedback Shift Register (LFSR).

```mermaid
flowchart LR
    subgraph "Data Whitening"
        direction LR
        OriginalData["Original Data"] --> XOR["XOR with LFSR Sequence"]
        LFSR["LFSR with Polynomial"] --> XOR
        XOR --> WhitenedData["Whitened Data"]
    end
```

Sources: [src/urh/signalprocessing/Encoding.py:384-472](), [src/urh/signalprocessing/Encoding.py:517-525]()

### Bit Order (LSB First)

Changes the byte order from Most Significant Bit (MSB) first to Least Significant Bit (LSB) first, or vice versa.

Sources: [src/urh/signalprocessing/Encoding.py:527-554]()

### Invert

Inverts all bits (0 becomes 1, 1 becomes 0).

Sources: [src/urh/signalprocessing/Encoding.py:592-598]()

### Substitution

Replaces bit patterns with other bit patterns according to a substitution table.

Sources: [src/urh/signalprocessing/Encoding.py:648-686]()

### External Program

Allows using external programs for custom encoding/decoding operations.

Sources: [src/urh/signalprocessing/Encoding.py:289-302](), [test/test_encoding.py:196-327]()

### EnOcean Protocol Encoding

Specific encoding used by EnOcean wireless devices.

Sources: [src/urh/signalprocessing/Encoding.py](), [test/test_encoding.py:80-159]()

### Cut Operations

Removes specific bit patterns or positions from the signal.

Sources: [src/urh/signalprocessing/Encoding.py:338-361](), [test/test_encoding.py:31-78]()

### Morse Code

Encodes/decodes Morse code sequences.

Sources: [src/urh/signalprocessing/Encoding.py:354-361](), [test/test_encoding.py:161-174]()

### Carrier Encoding

Adds or removes carrier patterns from the signal.

Sources: [src/urh/signalprocessing/Encoding.py:474-515]()

### Redundancy Encoding

Repeats each bit multiple times to add redundancy.

Sources: [src/urh/signalprocessing/Encoding.py:556-590]()

## Integration with Messages

The `Message` class uses the `Encoding` class to encode and decode its bits. Each message has a decoder (an instance of `Encoding`) associated with it.

### Key Properties and Methods

- `plain_bits`: The original bits of the message
- `decoded_bits`: The bits after decoding with the associated decoder
- `encoded_bits`: The bits after encoding with the associated decoder
- `decoder`: The encoding scheme used by this message

When decoding, the system can exclude certain parts of the message (labels) from decoding using the `exclude_from_decoding_labels` property.

```mermaid
sequenceDiagram
    participant User
    participant Message
    participant Encoding
    
    User->>Message: Set decoder
    Message->>Encoding: Construct with encoding chain
    User->>Message: Get decoded_bits
    Message->>Encoding: code(True, plain_bits)
    Encoding-->>Message: Return decoded bits
    Message-->>User: Return decoded_bits
    
    User->>Message: Get encoded_bits
    Message->>Encoding: code(False, plain_bits)
    Encoding-->>Message: Return encoded bits
    Message-->>User: Return encoded_bits
```

Sources: [src/urh/signalprocessing/Message.py:222-303]()

## Error Handling

The `Encoding` class includes an `ErrorState` enumeration to track and report encoding/decoding errors:

```python
class ErrorState:
    SUCCESS = "success"
    PREAMBLE_NOT_FOUND = "preamble not found"
    SYNC_NOT_FOUND = "sync not found"
    EOF_NOT_FOUND = "eof not found"
    WRONG_INPUT = "wrong input"
    MISSING_EXTERNAL_PROGRAM = "Please set external de/encoder program!"
    INVALID_CUTMARK = "cutmark is not valid"
    MISC = "general error"
    WRONG_PARAMETERS = "wrong parameters"
```

Sources: [src/urh/signalprocessing/Encoding.py:15-24]()

## Protocol Analysis with Encodings

The `ProtocolAnalyzer` class uses the `Encoding` class to decode messages extracted from signals and to encode messages for transmission.

### Decoding Process in Protocol Analyzer

1. Signal is demodulated to extract raw bits
2. Message boundaries are identified
3. Each message is associated with a decoder
4. Messages are decoded for display and analysis

```mermaid
flowchart TD
    Signal["Signal"] --> Demodulation["Demodulation"]
    Demodulation --> RawBits["Raw Bits"]
    RawBits --> MessageBoundaries["Identify Message Boundaries"]
    MessageBoundaries --> Messages["Create Messages"]
    Messages --> ApplyDecoder["Apply Decoder to Each Message"]
    ApplyDecoder --> DecodedMessages["Decoded Messages"]
    DecodedMessages --> Display["Display for Analysis"]
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:227-287](), [src/urh/signalprocessing/ProtocolAnalyzer.py:580-631]()

### Setting a Decoder for Messages

The `ProtocolAnalyzer` class provides a method to set a decoder for multiple messages:

```python
def set_decoder_for_messages(self, decoder: Encoding, messages=None):
    messages = messages if messages is not None else self.messages
    self.decoder = decoder
    for message in messages:
        message.decoder = decoder
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzer.py:221-225]()

## Common Encoding/Decoding Workflows

### Decoding a Received Signal

1. The signal is demodulated to extract bits
2. A protocol analyzer is created with these bits
3. An appropriate decoder is set for the protocol analyzer
4. The decoded bits are displayed in different views (bits, hex, ASCII)

### Encoding a Message for Transmission

1. A message is created with plain bits
2. An appropriate encoder is set for the message
3. The message is encoded
4. The encoded bits are modulated and transmitted

## Custom Encodings with External Programs

URH supports extending the encoding/decoding system with custom implementations through external programs:

1. Create scripts for encoding and decoding
2. Configure an encoding with the `settings.DECODING_EXTERNAL` type
3. Specify the paths to the encoder and decoder scripts

Example of configuring an external encoder/decoder:
```python
encoder = "/path/to/encoder.py"
decoder = "/path/to/decoder.py"
e = Encoding(["custom external", settings.DECODING_EXTERNAL, decoder + ";" + encoder])
```

The external programs should read from standard input and write to standard output, accepting the bits as a string parameter.

Sources: [src/urh/signalprocessing/Encoding.py:289-302](), [test/test_encoding.py:196-327]()

## Practical Examples

### Example: Decoding a Manchester Encoded Signal

Manchester encoding (implemented as "Edge" in URH) is commonly used in wireless protocols. To decode a Manchester encoded signal:

1. Set the encoding chain to include "Edge"
2. Apply the decoder to the raw signal bits
3. Display the decoded bits

### Example: Encoding with Data Whitening

Data whitening is often used to improve signal properties:

1. Configure the data whitening parameters (polynomial, sync bytes)
2. Set the encoding chain to include "Data Whitening"
3. Apply the encoder to the message bits
4. Transmit the encoded bits

Sources: [src/urh/signalprocessing/Encoding.py:384-472](), [test/test_encoding.py:329-359]()

## Performance Considerations

When working with large signals, encoding and decoding operations can be computationally intensive. The `Encoding` class is designed to be efficient, but complex encoding chains applied to large messages may impact performance.

---

# Page: Signal Generation and Simulation

# Signal Generation and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/pyinstaller_helper.py](data/pyinstaller_helper.py)
- [data/requirements.txt](data/requirements.txt)
- [src/urh/controller/GeneratorTabController.py](src/urh/controller/GeneratorTabController.py)
- [src/urh/signalprocessing/Modulator.py](src/urh/signalprocessing/Modulator.py)
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py](src/urh/signalprocessing/ProtocolAnalyzerContainer.py)
- [src/urh/ui/views/SimulatorMessageTableView.py](src/urh/ui/views/SimulatorMessageTableView.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_simulator_tab_gui.py](tests/test_simulator_tab_gui.py)
- [tests/utils_testing.py](tests/utils_testing.py)

</details>



The Signal Generation and Simulation subsystem allows users to create, modify, and transmit wireless signals based on defined protocols and modulation schemes. This page documents the architecture and functionality of the signal generation and simulation capabilities in URH.

For information about protocol analysis and decoding, see [Protocol Analysis](#5). For details on device interfaces and hardware connections, see [Device Abstraction Layer](#3).

## Signal Generation Overview

The signal generation system enables users to create modulated signals from protocol messages. These signals can be saved to files, sent directly to SDR hardware, or used in simulations.

```mermaid
flowchart TD
    subgraph "Generator Components"
        Generator["GeneratorTabController"]
        ModulatorManager["Modulators"]
        MessageTable["Message Table"]
        LabelList["Label List"]
        Fuzzer["Fuzzing Engine"]
    end

    subgraph "External Systems"
        SDR["SDR Hardware"]
        FileSystem["Signal Files"]
        Simulator["Simulator"]
    end

    Message["Protocol Message"] --> Generator
    Generator --> ModulatorManager
    Generator --> MessageTable
    Generator --> LabelList
    Generator --> Fuzzer
    
    ModulatorManager --> IQData["IQ Data"]
    IQData --> SDR
    IQData --> FileSystem
    IQData --> Simulator
    
    Fuzzer --> MessageTable
```

Sources: [src/urh/controller/GeneratorTabController.py:39-764](), [src/urh/signalprocessing/Modulator.py:17-389]()

## Modulation System

The modulation system is responsible for converting digital bits into analog signals through different modulation schemes. URH supports multiple modulation types for signal generation.

### Supported Modulation Types

| Modulation Type | Description | Parameters |
|-----------------|-------------|------------|
| ASK | Amplitude Shift Keying | Amplitude values (%) |
| FSK | Frequency Shift Keying | Frequency values (Hz) |
| PSK | Phase Shift Keying | Phase values (degrees) |
| GFSK | Gaussian Frequency Shift Keying | Frequency values (Hz), BT product |
| OQPSK | Offset Quadrature Phase Shift Keying | Phase values (degrees) |

The `Modulator` class handles conversion from bits to IQ samples using the configured modulation parameters.

```mermaid
classDiagram
    class Modulator {
        +name: str
        +carrier_freq_hz: float
        +carrier_amplitude: float
        +carrier_phase_deg: float
        +samples_per_symbol: int
        +sample_rate: float
        +modulation_type: str
        +bits_per_symbol: int
        +parameters: array
        +modulate(data, pause, start, dtype) IQArray
        +get_default_parameters() array
        +to_xml() Element
    }
    
    class IQArray {
        +data: ndarray
        +real
        +imag
        +min_max_for_dtype()
    }
    
    Modulator --> IQArray: creates
```

Sources: [src/urh/signalprocessing/Modulator.py:17-389]()

### Modulation Process

The modulation process converts binary message data into IQ samples that represent the analog signal:

1. The message bits are read from the protocol message
2. The modulator applies the selected modulation scheme to convert bits to samples
3. The resulting IQ data can be saved to a file, visualized, or transmitted

```mermaid
sequenceDiagram
    participant User
    participant Generator as "Generator Tab"
    participant Modulator
    participant Transmitter as "Transmitter (SDR/File)"
    
    User->>Generator: Create/Edit Message
    User->>Generator: Configure Modulation
    User->>Generator: Generate Signal
    Generator->>Modulator: modulate(message_bits)
    Modulator-->>Generator: IQ Samples
    Generator->>Transmitter: Send IQ Samples
```

Sources: [src/urh/controller/GeneratorTabController.py:465-535](), [src/urh/signalprocessing/Modulator.py:215-255]()

## Message Generation

The message generation system allows users to create protocol messages that can be modulated into signals. Messages can be created from scratch, imported from captured signals, or generated through fuzzing.

### Message Types and Structure

Messages consist of:
- Binary data (the actual message content)
- Modulation parameters (which modulation to use)
- Timing information (pauses between messages)
- Labels (marking specific parts of the message)

```mermaid
flowchart LR
    subgraph "Message Components"
        Data["Binary Data"]
        Modulator["Modulator Index"]
        Pause["Pause"]
        Labels["Protocol Labels"]
    end
    
    Data --> Message
    Modulator --> Message
    Pause --> Message
    Labels --> Message
    
    Message --> Generator["Generator"]
    Generator --> ModulatedSignal["Modulated Signal"]
```

Sources: [src/urh/controller/GeneratorTabController.py:98-110](), [src/urh/controller/GeneratorTabController.py:465-489]()

### Managing Pauses

Pauses between messages are essential for proper signal generation and transmission. The Generator tab provides functionality to:
- Add pauses between messages
- Edit pause durations
- Visualize timing information

The total transmission time is calculated based on message lengths, modulation parameters, and pauses.

Sources: [src/urh/controller/GeneratorTabController.py:396-448](), [src/urh/controller/GeneratorTabController.py:640-659]()

## Protocol Fuzzing

Fuzzing is a technique used to test protocol implementations by generating variations of valid messages. URH provides a comprehensive fuzzing system for wireless protocols.

### Fuzzing Modes

URH supports three fuzzing modes:

| Mode | Description |
|------|-------------|
| Successive | Modifies one label at a time, keeping others at default values |
| Concurrent | Modifies all labels simultaneously, cycling through available values |
| Exhaustive | Generates all possible combinations of label values (Cartesian product) |

```mermaid
flowchart TD
    OriginalMessage["Original Message"]
    
    subgraph "Fuzzing Modes"
        Successive["Successive Fuzzing"]
        Concurrent["Concurrent Fuzzing"]
        Exhaustive["Exhaustive Fuzzing"]
    end
    
    OriginalMessage --> Successive
    OriginalMessage --> Concurrent
    OriginalMessage --> Exhaustive
    
    Successive --> FuzzedMessages1["Fuzzed Messages"]
    Concurrent --> FuzzedMessages2["Fuzzed Messages"]
    Exhaustive --> FuzzedMessages3["Fuzzed Messages"]
    
    FuzzedMessages1 --> TestTarget["Test Target Device"]
    FuzzedMessages2 --> TestTarget
    FuzzedMessages3 --> TestTarget
```

Sources: [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:17-23](), [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:79-168]()

### Fuzzing Workflow

1. Define fuzzing labels on message fields
2. Configure fuzzing values for each label
3. Select fuzzing mode
4. Generate fuzzed messages
5. Transmit or simulate with fuzzed messages

Fuzzing can generate a large number of test messages, which can be used to test device behavior against invalid or unexpected inputs.

Sources: [src/urh/controller/GeneratorTabController.py:537-560](), [src/urh/controller/GeneratorTabController.py:574-606]()

## Simulation System

The Simulation system allows users to define and execute complex communication scenarios between virtual participants. This enables testing protocols without physical hardware or in controlled environments.

### Simulation Architecture

The simulation architecture consists of:
- Participants (virtual devices that send/receive messages)
- Messages (the data exchanged between participants)
- Rules (conditions that control message flow)
- Actions (operations performed during simulation)

```mermaid
classDiagram
    class SimulatorTabController {
        +simulator_scene
        +simulator_config
        +participant_table_model
        +simulator_message_table_model
        +get_simulator_dialog()
    }
    
    class SimulatorScene {
        +add_message_item()
        +add_rule()
        +add_goto_action()
        +add_sleep_action()
        +add_counter_action()
        +add_trigger_command_action()
    }
    
    class SimulatorConfig {
        +participants
        +get_all_messages()
        +get_all_items()
    }
    
    class SimulatorDialog {
        +simulator
        +device_settings_rx_widget
        +device_settings_tx_widget
    }
    
    SimulatorTabController --> SimulatorScene
    SimulatorTabController --> SimulatorConfig
    SimulatorTabController --> SimulatorDialog: creates
```

Sources: [tests/test_simulator_tab_gui.py:32-493](), [tests/test_simulator.py:36-335]()

### Simulation Process

The simulation process follows these steps:

1. Define participants and their roles (sender/receiver)
2. Create messages to be exchanged between participants
3. Define rules and conditions for message flow
4. Add actions (sleep, goto, counter, trigger external commands)
5. Run the simulation and monitor communication

```mermaid
sequenceDiagram
    participant User
    participant SimController as "Simulator Controller"
    participant Participant1 as "Participant A"
    participant Participant2 as "Participant B"
    
    User->>SimController: Configure Simulation
    User->>SimController: Start Simulation
    SimController->>Participant1: Activate
    
    loop Simulation Loop
        Participant1->>Participant2: Send Message
        Participant2->>SimController: Process Message
        SimController->>SimController: Check Rules
        SimController->>Participant2: Execute Actions
        Participant2->>Participant1: Send Response
    end
    
    User->>SimController: Stop Simulation
```

Sources: [tests/test_simulator.py:55-179](), [tests/test_simulator.py:180-311]()

## Integration with SDR Hardware

The generated signals can be sent directly to SDR hardware for transmission. URH supports various SDR devices through its [Device Abstraction Layer](#3).

### Transmission Options

| Method | Description | Use Case |
|--------|-------------|----------|
| File Export | Save signal to file | Offline analysis or sharing |
| Direct Transmission | Send to connected SDR | Real-time testing |
| Network SDR | Send over network interface | Remote testing |
| Continuous Mode | Stream large signals | Long messages or stress testing |

URH provides dialog interfaces for configuring transmission parameters such as sample rate, gain, and frequency.

Sources: [src/urh/controller/GeneratorTabController.py:695-751](), [src/urh/controller/GeneratorTabController.py:825-868]()

## Practical Usage Example

### Signal Generation Workflow

1. Create messages in the Generator tab
2. Configure modulation parameters
3. Add pauses between messages if needed
4. Generate the signal
5. Choose to save to file or transmit directly

```mermaid
flowchart TD
    Start[Start] --> CreateMessage["Create Message"]
    CreateMessage --> ConfigureModulation["Configure Modulation"]
    ConfigureModulation --> AddPauses["Add Pauses"]
    AddPauses --> GenerateSignal["Generate Signal"]
    
    GenerateSignal --> SaveToFile["Save to File"]
    GenerateSignal --> Transmit["Transmit via SDR"]
    GenerateSignal --> Simulate["Use in Simulation"]
    
    SaveToFile --> End[End]
    Transmit --> End
    Simulate --> End
```

### Advanced Features

The signal generation and simulation system provides several advanced features:

1. **Modulation Profiles**: Save and load modulation settings for reuse
2. **External Command Triggers**: Execute system commands during simulation
3. **Checksum Calculation**: Automatically calculate and update checksums
4. **Counter Actions**: Create sequences of incrementing values
5. **Flipper Zero Integration**: Export generated signals to Flipper Zero SubGHz format

Sources: [src/urh/controller/GeneratorTabController.py:803-823](), [tests/test_simulator.py:180-311]()

---

# Page: Message Generator

# Message Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/GeneratorTabController.py](src/urh/controller/GeneratorTabController.py)
- [src/urh/models/LabelValueTableModel.py](src/urh/models/LabelValueTableModel.py)
- [src/urh/models/PLabelTableModel.py](src/urh/models/PLabelTableModel.py)
- [src/urh/signalprocessing/ChecksumLabel.py](src/urh/signalprocessing/ChecksumLabel.py)
- [src/urh/signalprocessing/FieldType.py](src/urh/signalprocessing/FieldType.py)
- [src/urh/signalprocessing/MessageType.py](src/urh/signalprocessing/MessageType.py)
- [src/urh/signalprocessing/Modulator.py](src/urh/signalprocessing/Modulator.py)
- [src/urh/signalprocessing/ProtocoLabel.py](src/urh/signalprocessing/ProtocoLabel.py)
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py](src/urh/signalprocessing/ProtocolAnalyzerContainer.py)
- [src/urh/ui/views/LabelValueTableView.py](src/urh/ui/views/LabelValueTableView.py)
- [src/urh/ui/views/ProtocolTableView.py](src/urh/ui/views/ProtocolTableView.py)

</details>



## Purpose and Overview

The Message Generator is a key component of the Universal Radio Hacker (URH) that enables users to create, modify, and send custom messages for wireless protocol testing and analysis. It provides a powerful interface for defining message contents, adding protocol fields, configuring modulation parameters, and generating signals that can be transmitted via SDR hardware or exported as signal files.

This page covers the Message Generator's architecture, user interface, and key capabilities like message creation, protocol field labeling, fuzzing, and transmission. For information about signal simulation, see [Signal Generation and Simulation](#6).

Sources:
- [src/urh/controller/GeneratorTabController.py:39-894]()

## Architecture and Components

The Message Generator is built around several key components that work together to create and manage protocol messages.

### Message Generator Architecture

```mermaid
graph TD
    subgraph "Controller"
        GenController["GeneratorTabController"]
    end
    
    subgraph "UI Components"
        TreeProtocols["Protocol Tree View"]
        TableMessages["Message Table"]
        ListViewLabels["Label List View"]
        ModConfig["Modulation Settings"]
    end
    
    subgraph "Data Models"
        TreeModel["GeneratorTreeModel"]
        TableModel["GeneratorTableModel"]
        LabelModel["GeneratorListModel"]
    end
    
    subgraph "Signal Processing"
        ProtAnalyzerContainer["ProtocolAnalyzerContainer"]
        Modulator["Modulator"]
        Message["Message"]
        MessageType["MessageType"]
        ProtocolLabel["ProtocolLabel"]
    end
    
    GenController --> TreeModel
    GenController --> TableModel
    GenController --> LabelModel
    
    GenController --> Modulator
    
    TreeModel --> TreeProtocols
    TableModel --> TableMessages
    LabelModel --> ListViewLabels
    
    TableModel --> ProtAnalyzerContainer
    ProtAnalyzerContainer --> Message
    Message --> MessageType
    MessageType --> ProtocolLabel
```

The `GeneratorTabController` connects the UI components with the underlying data models and coordinates all message generation operations. It manages the protocol tree, message table, and label list views, handles user actions, and interacts with the modulation system.

Sources:
- [src/urh/controller/GeneratorTabController.py:39-94]()
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:23-204]()

## Message Structure

Messages in the Generator are represented by several interrelated classes that define the structure, content, and properties of a protocol message.

```mermaid
classDiagram
    class Message {
        +decoded_bits
        +encoded_bits
        +plain_bits
        +pause
        +modulator_index
        +message_type
    }
    
    class MessageType {
        +name
        +id
        +show
        +add_protocol_label()
        +remove()
    }
    
    class ProtocolLabel {
        +name
        +start
        +end
        +color_index
        +field_type
        +fuzz_me
        +fuzz_values
        +display_format_index
    }
    
    class ChecksumLabel {
        +data_ranges
        +category
        +checksum
        +calculate_checksum()
    }
    
    class FieldType {
        +caption
        +function
        +display_format_index
    }
    
    Message --> "1" MessageType: has
    MessageType --> "*" ProtocolLabel: contains
    ProtocolLabel <|-- ChecksumLabel: extends
    ProtocolLabel --> "0..1" FieldType: has
```

- **Message**: Contains the bit sequence and metadata (pause time, modulator settings)
- **MessageType**: Defines a type of message with a collection of protocol fields/labels
- **ProtocolLabel**: Represents a field within a message (e.g., preamble, address, data)
- **ChecksumLabel**: Special label for checksum fields that can be automatically calculated
- **FieldType**: Defines the function of a label (preamble, sync, address, etc.)

Sources:
- [src/urh/signalprocessing/MessageType.py:16-319]()
- [src/urh/signalprocessing/ProtocoLabel.py:11-296]()
- [src/urh/signalprocessing/FieldType.py:8-138]()
- [src/urh/signalprocessing/ChecksumLabel.py:12-158]()

## User Interface Components

The Message Generator tab provides an integrated interface for creating and managing messages:

```mermaid
graph LR
    subgraph "Generator Tab"
        TreeView["Protocol Tree View"]
        MsgTable["Message Table"]
        LabelList["Label List View"]
        SettingsPanel["Modulation Settings"]
        ActionButtons["Action Buttons"]
    end

    TreeView --> |"Select Protocol"| MsgTable
    MsgTable --> |"Select Message"| LabelList
    MsgTable --> |"Shows Message Content"| User
    LabelList --> |"Shows Protocol Fields"| User
    SettingsPanel --> |"Configure Modulation"| User
    ActionButtons --> |"Generate/Send/Fuzz"| User
```

1. **Protocol Tree View**: Hierarchical display of protocol files and message types
2. **Message Table**: Shows and allows editing of message bits in different formats
3. **Label List View**: Displays protocol labels (fields) for the selected message
4. **Modulation Settings**: Configuration panel for modulation parameters
5. **Action Buttons**: Controls for fuzzing, generating signals, and sending messages

Sources:
- [src/urh/controller/GeneratorTabController.py:51-86]()

## Creating and Editing Messages

### Message Management

Messages can be created, edited, and managed through the Message Table:

1. **Adding Messages**: Messages can be imported from protocol analysis, created new, or duplicated
2. **Editing Content**: Message bits can be edited directly in the table
3. **Pause Configuration**: Configure pause time between messages
4. **Saving/Loading**: Messages can be saved to or loaded from fuzzing profiles

```mermaid
sequenceDiagram
    participant User
    participant Generator as GeneratorTabController
    participant TableModel as GeneratorTableModel
    participant Protocol as ProtocolAnalyzerContainer
    participant Message
    
    User->>Generator: Create/Import message
    Generator->>TableModel: Add message
    TableModel->>Protocol: Store message
    
    User->>Generator: Edit message bits
    Generator->>TableModel: Update bits
    TableModel->>Message: Modify bits
    
    User->>Generator: Configure pause
    Generator->>Message: Set pause
    
    User->>Generator: Save fuzzing profile
    Generator->>Protocol: to_xml_file()
    
    User->>Generator: Load fuzzing profile
    Generator->>Protocol: from_xml_file()
```

Sources:
- [src/urh/controller/GeneratorTabController.py:752-786]()
- [src/urh/controller/GeneratorTabController.py:395-426]()

## Protocol Labels and Field Types

### Managing Protocol Fields

Protocol fields are defined using labels that mark specific sections of a message:

1. **Creating Labels**: Add labels to define fields like preamble, sync, address, data
2. **Field Types**: Assign functional types to labels (address, checksum, etc.)
3. **Display Formats**: Choose display format (Bit, Hex, ASCII, Decimal, BCD)
4. **Bit Order**: Configure bit and byte order for display (MSB/LSB, BE/LE)

```mermaid
graph TD
    subgraph "Label Creation and Management"
        CreateLabel["Create Label"]
        AssignType["Assign Field Type"]
        SetDisplay["Set Display Format"]
        ConfigBitOrder["Configure Bit Order"]
    end
    
    subgraph "Field Types"
        Preamble["Preamble"]
        Sync["Synchronization"]
        Address["Address (Src/Dst)"]
        Length["Length"]
        Type["Type"]
        Data["Data"]
        Checksum["Checksum"]
        Custom["Custom"]
    end
    
    CreateLabel --> AssignType
    AssignType --> SetDisplay
    SetDisplay --> ConfigBitOrder
    
    AssignType --> Preamble
    AssignType --> Sync
    AssignType --> Address
    AssignType --> Length
    AssignType --> Type
    AssignType --> Data
    AssignType --> Checksum
    AssignType --> Custom
```

Sources:
- [src/urh/signalprocessing/MessageType.py:174-209]()
- [src/urh/signalprocessing/ProtocoLabel.py:42-178]()
- [src/urh/signalprocessing/FieldType.py:8-45]()

## Modulation Configuration

### Signal Modulation

Messages must be modulated to convert digital bits into RF signals:

1. **Modulation Types**: Supports ASK, FSK, PSK, GFSK, OQPSK
2. **Parameters**: Configure carrier frequency, sample rate, symbol rate
3. **Multiple Modulation Profiles**: Different messages can use different modulation schemes

```mermaid
graph TD
    subgraph "Modulation Configuration"
        ModType["Modulation Type"]
        CarrierFreq["Carrier Frequency"]
        SampleRate["Sample Rate"]
        SymbolRate["Samples Per Symbol"]
        Parameters["Modulation Parameters"]
    end
    
    subgraph "Modulation Types"
        ASK["Amplitude Shift Keying"]
        FSK["Frequency Shift Keying"]
        PSK["Phase Shift Keying"]
        GFSK["Gaussian FSK"]
        OQPSK["Offset QPSK"]
    end
    
    ModType --> ASK
    ModType --> FSK
    ModType --> PSK
    ModType --> GFSK
    ModType --> OQPSK
    
    subgraph "Modulation Process"
        Message["Message Bits"]
        Modulator["Modulator.modulate()"]
        IQSamples["IQ Samples"]
    end
    
    Message --> Modulator
    ModType --> Modulator
    CarrierFreq --> Modulator
    SampleRate --> Modulator
    SymbolRate --> Modulator
    Parameters --> Modulator
    Modulator --> IQSamples
```

Sources:
- [src/urh/signalprocessing/Modulator.py:17-389]()
- [src/urh/controller/GeneratorTabController.py:356-369]()
- [src/urh/controller/GeneratorTabController.py:511-535]()

## Fuzzing Capabilities

### Protocol Fuzzing

The Message Generator includes powerful protocol fuzzing capabilities to generate variations of messages:

1. **Fuzzing Labels**: Define protocol fields that will be fuzzed (varied)
2. **Fuzz Values**: Specify possible values for each fuzzed field
3. **Fuzzing Modes**:
   - **Successive**: Fuzz one label at a time, keeping others at default value
   - **Concurrent**: Fuzz all labels simultaneously
   - **Exhaustive**: Generate all possible combinations (Cartesian product)

```mermaid
graph TD
    subgraph "Fuzzing Setup"
        CreateFuzzLabel["Create Fuzzing Label"]
        DefineFuzzValues["Define Fuzz Values"]
        SelectFuzzMode["Select Fuzzing Mode"]
    end
    
    subgraph "Fuzzing Modes"
        Successive["Successive Mode"]
        Concurrent["Concurrent Mode"]
        Exhaustive["Exhaustive Mode"]
    end
    
    subgraph "Fuzzing Process"
        RunFuzzing["Run Fuzzing"]
        GenerateVariations["Generate Message Variations"]
        AddToTable["Add Generated Messages to Table"]
    end
    
    CreateFuzzLabel --> DefineFuzzValues
    DefineFuzzValues --> SelectFuzzMode
    
    SelectFuzzMode --> Successive
    SelectFuzzMode --> Concurrent
    SelectFuzzMode --> Exhaustive
    
    Successive --> RunFuzzing
    Concurrent --> RunFuzzing
    Exhaustive --> RunFuzzing
    
    RunFuzzing --> GenerateVariations
    GenerateVariations --> AddToTable
```

The fuzzing process automatically creates message variations based on the configured fuzzing labels and mode. This is particularly useful for protocol discovery and security testing.

Sources:
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:80-146]()
- [src/urh/controller/GeneratorTabController.py:574-587]()
- [src/urh/signalprocessing/ProtocoLabel.py:80-146]()

## Sending and Exporting Messages

### Transmission and Export Options

Generated messages can be sent or exported in several ways:

1. **Generate Signal File**: Create signal files (.complex) with modulated signals
2. **Send via SDR**: Transmit directly using connected SDR hardware
3. **Network SDR Interface**: Send via network SDR interface
4. **Special Formats**: Export to formats for specific devices (e.g., Flipper Zero)
5. **Save/Load Profiles**: Save message configurations for later use

```mermaid
sequenceDiagram
    participant User
    participant Generator as GeneratorTabController
    participant Modulator
    participant FileOperator
    participant SendDialog
    participant SDRInterface
    
    User->>Generator: Click "Generate File"
    Generator->>Modulator: modulate_data()
    Modulator->>Generator: Return IQ samples
    Generator->>FileOperator: ask_signal_file_name_and_save()
    
    User->>Generator: Click "Send"
    Generator->>Modulator: modulate_data()
    Modulator->>Generator: Return IQ samples
    Generator->>SendDialog: Create dialog with samples
    SendDialog->>SDRInterface: Configure and transmit
    
    User->>Generator: Click "Network SDR"
    Generator->>SDRInterface: start_message_sending_thread()
    
    User->>Generator: Click "Save"
    Generator->>FileOperator: Save as XML profile
```

Sources:
- [src/urh/controller/GeneratorTabController.py:465-489]()
- [src/urh/controller/GeneratorTabController.py:698-750]()
- [src/urh/controller/GeneratorTabController.py:752-786]()
- [src/urh/controller/GeneratorTabController.py:825-836]()

## Workflow Examples

### Creating and Sending a Custom Message

```mermaid
graph TD
    A["Import/Create Message"] --> B["Edit Message Content"]
    B --> C["Add Protocol Labels"]
    C --> D["Configure Field Types"]
    D --> E["Set Modulation Parameters"]
    E --> F["Preview Signal"]
    F --> G["Send or Generate File"]
```

### Creating a Fuzzing Test

```mermaid
graph TD
    A["Create Base Message"] --> B["Add Protocol Fields"]
    B --> C["Create Fuzzing Label"]
    C --> D["Define Fuzz Values"]
    D --> E["Select Fuzzing Mode"]
    E --> F["Run Fuzzing"]
    F --> G["Send Generated Messages"]
```

Sources:
- [src/urh/controller/GeneratorTabController.py:574-587]()
- [src/urh/controller/GeneratorTabController.py:698-750]()

## Integration with Other URH Components

The Message Generator integrates with other URH components to provide a complete workflow for protocol analysis and testing:

1. **From Analysis to Generation**: Import decoded messages from Analysis tab
2. **From Generation to Simulation**: Use generated messages in the Simulator
3. **Hardware Integration**: Send messages directly to SDR hardware

By working with these components, the Message Generator forms a crucial part of the protocol reverse engineering and testing process in URH.

Sources:
- [src/urh/controller/GeneratorTabController.py:39-67]()

---

# Page: Fuzzing

# Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/cli/urh_cli.py](src/urh/cli/urh_cli.py)
- [src/urh/controller/GeneratorTabController.py](src/urh/controller/GeneratorTabController.py)
- [src/urh/dev/native/SoundCard.py](src/urh/dev/native/SoundCard.py)
- [src/urh/models/FuzzingTableModel.py](src/urh/models/FuzzingTableModel.py)
- [src/urh/signalprocessing/Modulator.py](src/urh/signalprocessing/Modulator.py)
- [src/urh/signalprocessing/ProtocolAnalyzerContainer.py](src/urh/signalprocessing/ProtocolAnalyzerContainer.py)
- [src/urh/ui/views/FuzzingTableView.py](src/urh/ui/views/FuzzingTableView.py)
- [src/urh/ui/views/TableView.py](src/urh/ui/views/TableView.py)
- [tests/cli/test_cli_logic.py](tests/cli/test_cli_logic.py)
- [tests/cli/test_cli_parsing.py](tests/cli/test_cli_parsing.py)
- [tests/data/TestProjectForCLI.xml](tests/data/TestProjectForCLI.xml)
- [tests/device/TestSoundCard.py](tests/device/TestSoundCard.py)

</details>



The Fuzzing system in Universal Radio Hacker (URH) enables users to automatically generate variations of messages for protocol testing and vulnerability discovery. This page documents the fuzzing capabilities, their implementation, and how to use them effectively. For information about message creation and modification in general, see [Message Generator](#6.1).

## Overview

Protocol fuzzing is a technique used to test the robustness of communication protocols by sending intentionally malformed or unexpected data to receivers. URH implements a flexible fuzzing system that allows you to define specific parts of messages to be modified with alternative values, and then generate variations according to different strategies.

```mermaid
flowchart TD
    subgraph "Fuzzing Process"
        A["Original Message"] --> B["Define Fuzzing Labels"]
        B --> C["Configure Fuzz Values"]
        C --> D["Select Fuzzing Mode"]
        D --> E["Generate Fuzzed Messages"]
        E --> F["Send Messages"]
    end
    
    subgraph "Fuzzing Modes"
        G["Successive"] 
        H["Concurrent"]
        I["Exhaustive"]
    end
    
    D --> G
    D --> H
    D --> I
```

Sources: [src/urh/controller/GeneratorTabController.py:574-605](). [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:17-21]().

## Fuzzing Architecture

The fuzzing system is built on top of the message generation infrastructure in URH, extending it with variation capabilities. Fuzzing is primarily implemented in the Generator tab of the application.

```mermaid
classDiagram
    class GeneratorTabController {
        +on_btn_fuzzing_clicked()
        +set_fuzzing_ui_status()
        +create_fuzzing_label()
        +show_fuzzing_dialog()
    }
    
    class FuzzingDialog {
        +fuzz_values
        +update_table()
        +add_fuzzing_values()
    }
    
    class ProtocolAnalyzerContainer {
        +fuzz(mode: FuzzMode)
        +fuzz_successive()
        +fuzz_concurrent()
        +fuzz_exhaustive()
        +create_fuzzing_label()
    }
    
    class FuzzingTableModel {
        +update()
        +add_range()
        +add_boundaries()
        +add_random()
    }
    
    class ProtocolLabel {
        +fuzz_values
        +active_fuzzing
        +add_decimal_fuzz_value()
    }
    
    class Fuzz {
        +redo()
        +undo()
    }
    
    GeneratorTabController --> FuzzingDialog: "opens"
    GeneratorTabController --> ProtocolAnalyzerContainer: "uses"
    FuzzingDialog --> FuzzingTableModel: "uses"
    FuzzingTableModel --> ProtocolLabel: "modifies"
    GeneratorTabController --> Fuzz: "executes"
    Fuzz --> ProtocolAnalyzerContainer: "calls fuzz methods"
```

Sources: [src/urh/controller/GeneratorTabController.py:12-16](). [src/urh/controller/GeneratorTabController.py:535-588](). [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:80-174]().

## Key Components

### Fuzzing Labels

A fuzzing label is a region in a message that is designated for fuzzing. It's a special type of protocol label with additional properties for fuzzing operations:

1. **Location**: Defined by start and end bit positions within a message
2. **Fuzz values**: Alternative bit patterns that can replace the original content
3. **Active state**: Whether the label participates in fuzzing operations

### Fuzzing Modes

URH supports three different fuzzing strategies:

| Mode | Description | Use Case |
|------|-------------|----------|
| Successive | For each label, fuzz one label at a time while keeping others at default | Testing individual field variations |
| Concurrent | Iterate through all labels simultaneously | Testing coordinated field changes |
| Exhaustive | Generate all possible combinations of fuzz values | Complete coverage testing |

Sources: [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:79-168]().

## Creating Fuzzing Labels

Fuzzing labels can be created directly in the message table by selecting a range of bits and using the context menu:

1. Right-click on a selection in the message table and select "Create label..."
2. Or use the table selection and click the "Fuzz" button
3. In the dialog that appears, configure the fuzzing values

```mermaid
sequenceDiagram
    participant User
    participant TableView as "TableMessages"
    participant GTC as "GeneratorTabController"
    participant Dialog as "FuzzingDialog"
    participant PAC as "ProtocolAnalyzerContainer"
    
    User->>TableView: "Select bit range"
    User->>TableView: "Right-click > Create label"
    TableView->>GTC: "create_label_triggered(row, start, end)"
    GTC->>PAC: "create_fuzzing_label(start, end, msg_index)"
    PAC-->>GTC: "Return new label"
    GTC->>Dialog: "show_fuzzing_dialog(label_index)" 
    Dialog-->>User: "Display fuzzing configuration"
    User->>Dialog: "Configure fuzz values"
    Dialog->>PAC: "Update label with fuzz values"
```

Sources: [src/urh/controller/GeneratorTabController.py:660-668](). [src/urh/ui/views/TableView.py:328-345]().

## Configuring Fuzz Values

In the Fuzzing Dialog, you can configure the values that will be used for fuzzing:

1. **Add individual values**: Manually specify bit patterns
2. **Add ranges**: Generate a sequence of values within a range (e.g., 0-255)
3. **Add boundaries**: Add values around numerical boundaries
4. **Add random values**: Generate random values within a range

The fuzz values can be viewed and edited in binary, hexadecimal, or ASCII representations.

Sources: [src/urh/models/FuzzingTableModel.py:117-153]().

## Executing Fuzzing

To generate fuzzed messages:

1. Create at least one fuzzing label in a message
2. Configure the fuzz values
3. Select the desired fuzzing mode (Successive, Concurrent, or Exhaustive)
4. Click the "Fuzz" button

The system will create new messages with the specified variations and add them to the message list:

```mermaid
flowchart TD
    A["Button Click"] --> B["GeneratorTabController.on_btn_fuzzing_clicked()"]
    B --> C["Create Fuzz Action"]
    C --> D["Push action to undo stack"]
    D --> E["ProtocolAnalyzerContainer.fuzz()"]
    E --> F["Generate message variations"]
    F --> G["Add messages to protocol"]
    G --> H["Update message table"]
    H --> I["Update checksums"]
```

Sources: [src/urh/controller/GeneratorTabController.py:574-587](). [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:80-144]().

## Fuzzing Implementation Details

### Message Generation

When fuzzing is initiated, URH generates new variations of messages based on the fuzzing labels and selected mode:

```mermaid
flowchart LR
    A["Original Message"] --> B["Apply Fuzzing Combinations"]
    B --> C1["Successive Mode: 
    One label at a time"]
    B --> C2["Concurrent Mode: 
    All labels simultaneously"]
    B --> C3["Exhaustive Mode: 
    All possible combinations"]
    
    C1 --> D["Generated Messages"]
    C2 --> D
    C3 --> D
```

The fuzzing process is implemented in the `fuzz` method of `ProtocolAnalyzerContainer`, which accepts a `FuzzMode` parameter to determine the strategy:

- **Successive mode**: For each fuzzing label, creates a separate message for each fuzz value while keeping other labels unchanged
- **Concurrent mode**: Creates messages by incrementing through all labels' fuzz values simultaneously
- **Exhaustive mode**: Creates messages for all possible combinations of fuzz values across all labels

Sources: [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:80-145]().

### Combination Generation

The combination generation differs for each mode:

- **Successive**: Creates simple combinations with one field variation per message
  ```python
  combinations = [(l.start, l.end, fuzz_val) for l in labels for fuzz_val in l.fuzz_values[1:]]
  ```

- **Concurrent**: Creates combinations by incrementing all labels in parallel
  ```python
  num_values = numpy.max([len(l.fuzz_values) for l in labels]) if labels else 0
  f = lambda index, label: index if index < len(label.fuzz_values) else 0
  combinations = [[(l.start, l.end, l.fuzz_values[f(j, l)]) for l in labels] for j in range(1, num_values)]
  ```

- **Exhaustive**: Creates the Cartesian product of all fuzz values
  ```python
  pool = [[(l.start, l.end, fv) for fv in l.fuzz_values[1:]] for l in labels]
  combinations = list(itertools.product(*pool)) if labels else []
  ```

Sources: [src/urh/signalprocessing/ProtocolAnalyzerContainer.py:90-110]().

## Fuzzing UI

The fuzzing user interface consists of several components:

1. **Fuzzing section in Generator tab**: Contains radio buttons for selecting the fuzzing mode and the Fuzz button
2. **FuzzingDialog**: Allows configuration of fuzzing labels and values
3. **FuzzingTableView/Model**: Displays and manages fuzz values

The UI dynamically updates to enable or disable fuzzing options based on the current state:

```mermaid
flowchart TD
    A["set_fuzzing_ui_status()"] --> B{"Any active fuzzing labels?"}
    B -- Yes --> C["Enable Fuzz button"]
    B -- No --> D["Disable Fuzz button"]
    C --> E{"Multiple labels per message?"}
    E -- Yes --> F["Enable all fuzzing modes"]
    E -- No --> G["Enable only one fuzzing mode"]
```

Sources: [src/urh/controller/GeneratorTabController.py:589-612](). [src/urh/models/FuzzingTableModel.py:10-47]().

## Sending Fuzzed Messages

After generating fuzzed messages, you can:

1. Send them directly to a SDR device
2. Save them to a file
3. Send them via a network SDR interface
4. Export to specialized formats (e.g., Flipper Zero .sub format)

The transmission process uses the same mechanisms as other message sending in URH, with messages being modulated according to the configured modulation scheme before transmission.

Sources: [src/urh/controller/GeneratorTabController.py:694-751](). [src/urh/controller/GeneratorTabController.py:825-868]().

## Best Practices for Effective Fuzzing

1. **Start with well-defined test cases**: Create a base of working messages before fuzzing
2. **Target specific fields**: Focus fuzzing on fields that handle variable data or affect protocol state
3. **Use appropriate mode**:
   - Use Successive mode for initial testing of individual fields
   - Use Concurrent mode for testing coordinated field changes
   - Use Exhaustive mode only for small labels to avoid explosion of test cases
4. **Observe carefully**: Monitor the device under test for unusual responses, crashes or errors
5. **Maintain checksums**: Update checksums after fuzzing if the protocol requires valid checksums

## Limitations and Considerations

1. Exhaustive fuzzing can generate a large number of messages, which may impact performance
2. Consider using the continuous send mode for long fuzzing sessions
3. URH doesn't automatically detect protocol vulnerabilities; observation and analysis are required
4. Some devices may have rate limiting or lockout mechanisms that affect fuzzing effectiveness

## Related Pages

- [Message Generator](#6.1): Details on creating and managing messages
- [Signal Generation and Simulation](#6): Overview of signal generation capabilities
- [Encoding/Decoding](#5.3): Information about message encoding and decoding

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/MainController.py](src/urh/controller/MainController.py)
- [src/urh/ui/ui_main.py](src/urh/ui/ui_main.py)
- [src/urh/ui/ui_signal_frame.py](src/urh/ui/ui_signal_frame.py)
- [src/urh/ui/views/TextEditProtocolView.py](src/urh/ui/views/TextEditProtocolView.py)

</details>



This page documents the main user interface components of the Universal Radio Hacker (URH) application. It explains the structure and functionality of the primary UI elements, including the main window, tab system, and signal visualization components. For information about specific dialogs like the Send/Receive Dialog, see [Send/Receive Dialog](#7.1).

## Main Window Layout

The URH main window is organized into a flexible layout with several key areas:

```mermaid
graph TB
    subgraph "URH Main Window"
        Menubar["Menu Bar"]
        Splitter["Main Splitter"]
        StatusArea["Status Area"]
        
        Menubar --> Splitter
        Splitter --> StatusArea
        
        subgraph "Left Panel"
            FileTree["File Tree Browser"]
            ProjectTabs["Project Info Tabs"]
        end
        
        subgraph "Right Panel"
            TabWidget["Main Tab Widget"]
        end
        
        Splitter --> FileTree
        FileTree --> ProjectTabs
        Splitter --> TabWidget
    end
```

The main window uses a horizontal splitter that divides the interface into two main sections:

1. **Left Panel**: Contains a file browser and project information tabs
2. **Right Panel**: Houses the main tab widget with the four functional areas of URH

Sources: [src/urh/controller/MainController.py:29-182](), [src/urh/ui/ui_main.py:14-172]()

### File Browser and Project Panel

The left side of the main window contains:

- **File Tree Browser**: Allows navigation of the file system to open signal files
- **Project Information**: Contains tabs for:
  - Participants: List of signal participants in the current project
  - Description: Text area for project documentation

Users can show or hide the file tree panel using the "Show file tree" option in the Edit menu or by pressing F10.

Sources: [src/urh/controller/MainController.py:347-349](), [src/urh/ui/ui_main.py:42-126]()

### Main Tab Widget

The right side of the main window hosts a tab widget with four primary tabs:

```mermaid
graph LR
    subgraph "Main Tab Widget"
        InterpretationTab["Interpretation Tab"]
        AnalysisTab["Analysis Tab"]
        GeneratorTab["Generator Tab"]
        SimulatorTab["Simulator Tab"]
    end
    
    InterpretationTab -->|"Pass decoded\nsignals"| AnalysisTab
    AnalysisTab -->|"Use message\ntypes"| GeneratorTab
    GeneratorTab -->|"Configure\nsimulation"| SimulatorTab
```

Each tab represents a different stage in the signal analysis and manipulation workflow:

1. **Interpretation Tab**: For loading, viewing, and demodulating raw signals
2. **Analysis Tab**: For interpreting and analyzing protocol messages from signals
3. **Generator Tab**: For creating and modifying protocol messages
4. **Simulator Tab**: For simulating device communication using created messages

Sources: [src/urh/controller/MainController.py:57-83](), [src/urh/ui/ui_main.py:127-163]()

## Menu Structure

URH provides a comprehensive menu system with the following main menus:

### File Menu

Contains options for project management and signal acquisition:

- New/Open/Save project options
- Open files and directories
- Recent files list
- Signal recording and spectrum analysis tools
- Import options

### Edit Menu

Provides access to configuration and view options:

- Decoding settings
- Application options
- View settings (file tree, fullscreen)
- Signal detection settings

### Help Menu

Contains information about the application:

- About URH
- About Qt (framework used)

Sources: [src/urh/ui/ui_main.py:173-427](), [src/urh/controller/MainController.py:204-361]()

## Tab Controllers and Their Relationship

The URH interface is powered by a set of controllers that manage the functionality of each tab:

```mermaid
classDiagram
    class MainController {
        +ui: Ui_MainWindow
        +signal_tab_controller
        +compare_frame_controller
        +generator_tab_controller
        +simulator_tab_controller
        +undo_group
        +project_manager
    }
    
    class SignalTabController {
        +signal_frames[]
        +signal_undo_stack
        +add_signal_frame()
        +add_empty_frame()
        +close_all()
    }
    
    class CompareFrameController {
        +protocol_undo_stack
        +proto_analyzer
        +decodings
        +set_shown_protocols()
    }
    
    class GeneratorTabController {
        +generator_undo_stack
        +table_model
        +modulators
        +refresh_modulators()
    }
    
    class SimulatorTabController {
        +simulator_config
        +simulator_scene
        +simulator_message_table
    }
    
    MainController --> SignalTabController
    MainController --> CompareFrameController
    MainController --> GeneratorTabController
    MainController --> SimulatorTabController
    
    SignalTabController ..> CompareFrameController: signals_created
    CompareFrameController ..> GeneratorTabController: protocol_data
    GeneratorTabController ..> SimulatorTabController: message_data
```

This architecture follows the Model-View-Controller pattern, with each tab controller managing its specific UI components and interacting with the data models.

Sources: [src/urh/controller/MainController.py:44-96]()

## Interpretation Tab

The Interpretation tab is dedicated to viewing and manipulating raw signals. It allows users to:

- Visualize signal waveforms and spectrograms
- Demodulate signals
- Configure signal parameters (modulation type, samples per symbol, etc.)
- Extract protocol information from signals

### Signal Frame Components

Each signal in the Interpretation tab is displayed in a SignalFrame, which contains:

```mermaid
graph TB
    subgraph "SignalFrame"
        Header["Signal Header (Name, Type, Controls)"]
        Splitter["Vertical Splitter"]
        
        subgraph "Upper Area"
            SignalView["Signal View\n(EpicGraphicView)"]
            SpectrogramView["Spectrogram View"]
            YScaleSlider["Y-Scale Slider"]
        end
        
        subgraph "Lower Area"
            ProtocolView["Protocol View\n(TextEditProtocolView)"]
        end
        
        subgraph "Left Panel"
            SignalControls["Signal Parameters\nand Configuration"]
        end
        
        Header --> Splitter
        Splitter --> Upper Area
        Splitter --> Lower Area
        SignalControls --- Header
    end
```

The SignalFrame provides:

1. **Signal Visualization**: 
   - Analog view (raw signal)
   - Demodulated view (bits)
   - Spectrogram view (frequency analysis)
   - I/Q view (complex signal components)

2. **Signal Configuration**:
   - Modulation type (ASK, FSK, PSK)
   - Samples per symbol
   - Noise threshold
   - Error tolerance
   - Center/offset values

3. **Protocol Extraction**:
   - View demodulated data as bits, hex, or ASCII
   - Navigate and edit protocol data
   - Link protocol selection with signal view

Sources: [src/urh/ui/ui_signal_frame.py:13-862]()

## Analysis Tab

The Analysis tab provides tools for analyzing protocol messages extracted from signals:

- Protocol table for viewing and comparing messages
- Message type and label configuration 
- Message filtering and organization
- Protocol export and import

The tab allows users to:

- Compare multiple protocol messages
- Group messages into message types
- Define and identify field meanings within messages
- Analyze patterns in the protocol data

Sources: [src/urh/controller/MainController.py:61-66]()

## Generator Tab

The Generator tab enables users to create and modify protocol messages for transmission:

- Protocol message creation and editing
- Modulation parameter configuration
- Signal generation preview
- Message transmission to devices

This tab is useful for:
- Creating messages based on analyzed protocols
- Testing device responses to specific commands
- Fuzzing protocol fields for security testing

Sources: [src/urh/controller/MainController.py:70-74]()

## Simulator Tab

The Simulator tab provides a visual environment for creating and testing communication flows:

- Visual simulation scene for designing device interactions
- Participant configuration for multiple devices
- Message sequence definition
- Live simulation execution

The simulator allows users to:
- Create complex device interaction scenarios
- Test protocol behaviors in controlled environments
- Verify device responses to specific messages

Sources: [src/urh/controller/MainController.py:76-81]()

## TextEditProtocolView Component

The protocol view component appears in signal frames and allows viewing protocol data in different formats:

```mermaid
graph TB
    subgraph "TextEditProtocolView"
        TextView["Text Area"]
        ContextMenu["Context Menu"]
        
        TextView --- ContextMenu
        
        subgraph "View Options"
            BitsView["Bits View"]
            HexView["Hex View"]
            ASCIIView["ASCII View"]
        end
        
        subgraph "Actions"
            ParticipantAssignment["Participant Assignment"]
            ZoomToBits["Zoom to Bits in Signal"]
            LineWrap["Toggle Line Wrap"]
        end
        
        ContextMenu --> View Options
        ContextMenu --> Actions
    end
```

This component provides:
- Multiple viewing formats (bits, hex, ASCII)
- Participant assignment for messages
- Synchronization with signal selection
- Context menu for additional actions

Sources: [src/urh/ui/views/TextEditProtocolView.py:6-156]()

## User Interface Workflow

The typical workflow through the URH interface follows this progression:

1. **Signal Acquisition**: 
   - Load signals from files or record new signals using the Record Dialog
   - Signals appear in the Interpretation tab

2. **Signal Analysis**:
   - Configure signal parameters (modulation, samples per symbol, etc.)
   - Demodulate signal to extract binary data
   - Visualize signal in different views (analog, demodulated, spectrogram)

3. **Protocol Analysis**:
   - Extract protocol messages from demodulated signals
   - Compare and analyze messages in the Analysis tab
   - Identify message types and field meanings

4. **Message Generation**:
   - Create new messages based on analyzed protocols in the Generator tab
   - Configure modulation parameters for transmission
   - Test messages by sending to devices

5. **Simulation**:
   - Create communication scenarios in the Simulator tab
   - Define participant behaviors and message sequences
   - Run simulations to test protocol behaviors

This workflow represents the complete signal analysis pipeline from acquisition to simulation, with each tab representing a specific stage in the process.

Sources: [src/urh/controller/MainController.py:44-96](), [src/urh/controller/MainController.py:807-850]()

## Interface Settings and Preferences

URH provides various settings to customize the user interface:

- Default view mode (bits, hex, ASCII)
- Signal visualization preferences
- Protocol display options
- Automatic signal detection settings
- File tree visibility toggle

These settings can be configured through the Options dialog accessed from the Edit menu.

Sources: [src/urh/controller/MainController.py:600-607](), [src/urh/controller/MainController.py:246-248]()

---

# Page: Send/Receive Dialog

# Send/Receive Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py](src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py)
- [src/urh/plugins/NetworkSDRInterface/settings.ui](src/urh/plugins/NetworkSDRInterface/settings.ui)
- [src/urh/ui/ui_send_recv.py](src/urh/ui/ui_send_recv.py)
- [tests/test_analysis_tab_GUI.py](tests/test_analysis_tab_GUI.py)
- [tests/test_generator.py](tests/test_generator.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_project_manager.py](tests/test_project_manager.py)
- [tests/test_send_recv_dialog_gui.py](tests/test_send_recv_dialog_gui.py)
- [tests/test_signal_tab_GUI.py](tests/test_signal_tab_GUI.py)

</details>



The Send/Receive Dialog is a central component in URH that enables users to interact with Software Defined Radio (SDR) devices for capturing, transmitting, and analyzing wireless signals. This page explains how to use the dialog for various signal operations and describes its underlying implementation.

For information about signal processing and analysis after capture, see [Signal Processing](#4).

## Overview

The Send/Receive Dialog serves as the primary interface between URH and various SDR devices, allowing users to:

1. Receive/record signals from SDR hardware
2. Send pre-defined signals to transmitting devices
3. Continuously send modulated signals
4. Analyze spectrum characteristics of received signals
5. Sniff and decode protocol messages

The dialog adapts its user interface based on the selected operation mode, providing specialized controls and visualizations for each function.

Sources: [tests/test_send_recv_dialog_gui.py:61-65](), [src/urh/ui/ui_send_recv.py:12-30]()

## Dialog Structure and Components

```mermaid
graph TD
    subgraph "Send/Receive Dialog"
        DeviceSettings["Device Settings Panel"]
        ControlPanel["Control Panel"]
        VisualizationArea["Signal Visualization Area"]
        StatusArea["Status Area"]
        
        ControlPanel --> StartButton["Start Button"]
        ControlPanel --> StopButton["Stop Button"]
        ControlPanel --> SaveButton["Save Button"]
        ControlPanel --> ClearButton["Clear Button"]
        
        StatusArea --> ProgressBars["Progress Bars"]
        StatusArea --> StatusLabels["Status Labels"]
        
        ViewModeSwitcher["View Mode Switcher"]
    end

    ViewModeSwitcher --> ReceiveView["Receive View"]
    ViewModeSwitcher --> SendView["Send View"]
    ViewModeSwitcher --> ContinuousSendView["Continuous Send View"]
    ViewModeSwitcher --> SpectrumView["Spectrum View"]
    ViewModeSwitcher --> SniffView["Sniff View"]
```

Sources: [src/urh/ui/ui_send_recv.py:31-324](), [tests/test_send_recv_dialog_gui.py:107-129]()

The dialog is divided into several key areas:

1. **Device Settings Panel**: Configure SDR device parameters
2. **Control Panel**: Buttons for starting/stopping operations and saving data
3. **Visualization Area**: Displays the signal or spectrum being received/sent
4. **Status Area**: Shows progress and status information
5. **View Mode Switcher**: Changes between different operation modes

## Dialog Controllers and Operation Modes

URH implements the Send/Receive Dialog through several specialized controllers, each handling a specific operation mode:

```mermaid
classDiagram
    class SendRecvDialogController {
        +device: VirtualDevice
        +device_settings_widget
        +start()
        +stop()
        +save_signal()
    }
    
    SendRecvDialogController <|-- ReceiveDialog
    SendRecvDialogController <|-- SendDialog
    SendRecvDialogController <|-- ContinuousSendDialog
    SendRecvDialogController <|-- SpectrumDialogController
    SendRecvDialogController <|-- ProtocolSniffDialog
    
    ReceiveDialog --> VirtualDevice: uses
    SendDialog --> VirtualDevice: uses
    ContinuousSendDialog --> VirtualDevice: uses
    SpectrumDialogController --> VirtualDevice: uses
    ProtocolSniffDialog --> VirtualDevice: uses
    
    class VirtualDevice {
        +Mode enum
        +backend
        +start()
        +stop()
        +samples_to_send
    }
    
    VirtualDevice --> NetworkSDRInterfacePlugin: can use
    
    class NetworkSDRInterfacePlugin {
        +start_tcp_server_for_receiving()
        +send_raw_data()
        +send_raw_data_continuously()
    }
```

Sources: [tests/test_send_recv_dialog_gui.py:68-122](), [tests/test_plugins.py:132-156]()

### Controller Types

1. **ReceiveDialog**: For recording signals from SDR devices
2. **SendDialog**: For transmitting pre-defined signal samples
3. **ContinuousSendDialog**: For continuously transmitting modulated signals
4. **SpectrumDialogController**: For spectrum analysis
5. **ProtocolSniffDialog**: For capturing and decoding protocol messages

Each controller specializes the base dialog to provide functionality specific to its operation mode.

## Device Configuration and Settings

The Send/Receive Dialog allows configuration of various device parameters through the Device Settings Widget:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| Device | The SDR device to use | HackRF, RTL-SDR, Network SDR |
| Frequency | Center frequency in Hz | 433.92 MHz |
| Sample Rate | Samples per second | 2 MHz |
| Bandwidth | Receiver bandwidth | 1 MHz |
| Gain | Receiver gain | 20 dB |
| Direct Sampling | Direct sampling mode for RTL-SDR | Off, I, Q |
| Frequency Correction | PPM correction | 0 |
| Number of Repeats | For sending mode | 1 (once), 0 (infinite) |

Sources: [tests/test_send_recv_dialog_gui.py:445-508]()

### Network SDR Interface Settings

When using the Network SDR device, additional network-specific settings are available:

| Setting | Description |
|---------|-------------|
| Client IP | IP address to send data to (when sending) |
| Client Port | Port to send data to (when sending) |
| Server Port | Port to listen on (when receiving) |

Sources: [src/urh/plugins/NetworkSDRInterface/settings.ui:36-174](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:81-93]()

## Using the Send/Receive Dialog

### Workflow for Receiving Signals

```mermaid
sequenceDiagram
    participant User
    participant Dialog as ReceiveDialog
    participant Device as VirtualDevice
    participant SDR as SDR Hardware
    
    User->>Dialog: Configure device (freq, sample rate)
    User->>Dialog: Click Start button
    Dialog->>Device: start()
    Device->>SDR: Setup and begin receiving
    
    loop Receiving
        SDR->>Device: Deliver samples
        Device->>Dialog: Update buffer
        Dialog->>User: Display signal
    end
    
    User->>Dialog: Click Stop button
    Dialog->>Device: stop()
    Device->>SDR: Stop receiving
    
    User->>Dialog: Click Save button
    Dialog->>User: Show save dialog
    User->>Dialog: Specify filename
    Dialog->>User: Signal saved to file
```

Sources: [tests/test_send_recv_dialog_gui.py:152-184]()

### Workflow for Sending Signals

```mermaid
sequenceDiagram
    participant User
    participant Dialog as SendDialog
    participant Device as VirtualDevice
    participant SDR as SDR Hardware
    
    User->>Dialog: Load signal or select from Generator
    User->>Dialog: Configure device settings
    User->>Dialog: Set number of repeats
    User->>Dialog: Click Start button
    
    Dialog->>Device: Set samples_to_send
    Dialog->>Device: start()
    Device->>SDR: Setup and begin transmission
    
    loop Sending
        Device->>SDR: Send samples
        Device->>Dialog: Update progress
        Dialog->>User: Show progress
    end
    
    Device->>Dialog: Sending finished
    Dialog->>User: Update status ("Sending finished")
```

Sources: [tests/test_send_recv_dialog_gui.py:218-246]()

### Workflow for Spectrum Analysis

```mermaid
sequenceDiagram
    participant User
    participant Dialog as SpectrumDialogController
    participant Device as VirtualDevice
    participant SDR as SDR Hardware
    
    User->>Dialog: Configure device settings
    User->>Dialog: Click Start button
    Dialog->>Device: start()
    Device->>SDR: Setup and begin receiving
    
    loop Analyzing
        SDR->>Device: Deliver samples
        Device->>Dialog: Update buffer
        Dialog->>Dialog: Compute FFT
        Dialog->>User: Display spectrum and spectrogram
    end
    
    User->>Dialog: Click Stop button
    Dialog->>Device: stop()
    Device->>SDR: Stop receiving
```

Sources: [tests/test_send_recv_dialog_gui.py:186-216]()

## Integration with Device Abstraction Layer

The Send/Receive Dialog uses URH's device abstraction layer to communicate with SDR hardware:

```mermaid
graph TD
    subgraph "Send/Receive Dialog"
        SD["SendDialog"]
        RD["ReceiveDialog"]
        CSD["ContinuousSendDialog"]
        SPC["SpectrumDialogController"]
        PSD["ProtocolSniffDialog"]
    end
    
    SD --> VD["VirtualDevice"]
    RD --> VD
    CSD --> VD
    SPC --> VD
    PSD --> VD
    
    VD --> BH["BackendHandler"]
    BH --> NB["Native Backend"]
    BH --> GB["GNU Radio Backend"]
    BH --> NP["NetworkSDRInterfacePlugin"]
    
    NB --> |"Native Drivers"| SDRHardware["SDR Hardware"]
    GB --> |"GNU Radio"| SDRHardware
    NP --> |"TCP Socket"| ExternalApp["External Application"]
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:18-31](), [tests/test_send_recv_dialog_gui.py:142-149]()

The NetworkSDRInterfacePlugin allows the dialog to connect to external applications or SDR devices over a network connection, which is particularly useful for distributed setups or when the SDR hardware is connected to a different machine.

## Network SDR Interface

The Network SDR Interface is a special virtual device that communicates over TCP/IP:

1. **For Receiving**: Creates a TCP server that listens for incoming connections. The external application connects to this server and sends IQ samples.

2. **For Sending**: Connects to a specified TCP server (typically run by an external application) and sends IQ samples.

```mermaid
sequenceDiagram
    participant URH
    participant TCP
    participant ExternalApp
    
    Note over URH,ExternalApp: Receiving Mode
    URH->>TCP: Start TCP server on specified port
    ExternalApp->>TCP: Connect to URH's server port
    ExternalApp->>TCP: Send IQ samples
    TCP->>URH: Deliver IQ samples
    URH->>URH: Process and display samples
    
    Note over URH,ExternalApp: Sending Mode
    URH->>TCP: Connect to external app's port
    URH->>TCP: Send IQ samples
    TCP->>ExternalApp: Deliver IQ samples
    ExternalApp->>ExternalApp: Process samples
```

Sources: [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:207-231](), [src/urh/plugins/NetworkSDRInterface/NetworkSDRInterfacePlugin.py:234-281]()

## Signal Visualization

The Send/Receive Dialog provides different visualization methods depending on the operation mode:

1. **Receive/Send Mode**: Shows the signal waveform
2. **Spectrum Mode**: Shows the frequency spectrum and spectrogram
3. **Sniff Mode**: Shows both the signal and decoded protocol messages

The visualization is updated in real-time as data is received or sent, providing immediate feedback to the user.

Sources: [src/urh/ui/ui_send_recv.py:224-308]()

## Common Operations

### Editing Signals Before Sending

In Send mode, the dialog provides an editable view of the signal, allowing users to modify it before transmission. Changes can include:

- Deleting parts of the signal
- Adjusting amplitude
- Setting custom pause times between repetitions

Sources: [tests/test_send_recv_dialog_gui.py:398-426](), [src/urh/ui/ui_send_recv.py:238-246]()

### Continuous Sending

The Continuous Send mode allows for ongoing transmission of messages, which is useful for:

- Stress testing receivers
- Testing protocol implementations
- Simulating device behavior

This mode uses a ring buffer to efficiently manage the continuous transmission of data.

Sources: [tests/test_send_recv_dialog_gui.py:248-298]()

### Protocol Sniffing

The Sniff mode combines signal reception with protocol decoding, allowing users to:

1. Capture signals from devices
2. Decode the signals into binary data in real-time
3. View the decoded messages
4. Transfer the decoded messages to the Analysis tab for further inspection

Sources: [tests/test_send_recv_dialog_gui.py:300-396]()

## Conclusion

The Send/Receive Dialog is a versatile interface that provides extensive capabilities for interacting with SDR devices. By supporting multiple operation modes and device types, it enables a wide range of signal capture, analysis, and transmission scenarios, making it a core component of URH's functionality.

For further information on working with the captured signals, see [Signal Processing](#4) and [Protocol Analysis](#5).

---

# Page: Signal View

# Signal View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/SignalTabController.py](src/urh/controller/SignalTabController.py)
- [src/urh/plugins/InsertSine/InsertSinePlugin.py](src/urh/plugins/InsertSine/InsertSinePlugin.py)
- [src/urh/plugins/InsertSine/insert_sine_dialog.ui](src/urh/plugins/InsertSine/insert_sine_dialog.ui)
- [src/urh/ui/ui_signal_frame.py](src/urh/ui/ui_signal_frame.py)
- [src/urh/ui/views/EditableGraphicView.py](src/urh/ui/views/EditableGraphicView.py)
- [src/urh/ui/views/EpicGraphicView.py](src/urh/ui/views/EpicGraphicView.py)
- [src/urh/ui/views/SelectableGraphicView.py](src/urh/ui/views/SelectableGraphicView.py)
- [src/urh/ui/views/TextEditProtocolView.py](src/urh/ui/views/TextEditProtocolView.py)
- [src/urh/ui/views/ZoomAndDropableGraphicView.py](src/urh/ui/views/ZoomAndDropableGraphicView.py)
- [src/urh/ui/views/ZoomableGraphicView.py](src/urh/ui/views/ZoomableGraphicView.py)
- [src/urh/util/Formatter.py](src/urh/util/Formatter.py)

</details>



The Signal View is a core component of the Universal Radio Hacker (URH) that provides a graphical interface for visualizing, analyzing, and manipulating signal data. It serves as the main interactive display within the Interpretation tab of URH, allowing users to view signals in various formats, make selections, perform edits, and interact with the signal in different ways.

For information about the overall Analysis view, see [Analysis View](#7.3). For details on signal generation, see [Signal Generation and Simulation](#6).

## Overview and Architecture

The Signal View is built upon a hierarchical class structure that progressively adds functionality through inheritance. At the most basic level is the zooming capability, followed by selection functionality, editing features, and finally the specialized implementation for the Interpretation tab.

### Class Hierarchy

```mermaid
graph TD
    ZoomableGraphicView["ZoomableGraphicView"] --> SelectableGraphicView["SelectableGraphicView"]
    SelectableGraphicView --> EditableGraphicView["EditableGraphicView"]
    EditableGraphicView --> EpicGraphicView["EpicGraphicView"]
```

Each class in this hierarchy adds specific functionality:

- **ZoomableGraphicView**: Provides basic zooming functionality and viewport management
- **SelectableGraphicView**: Adds the ability to select regions of the signal
- **EditableGraphicView**: Implements editing capabilities (copy, paste, delete, etc.)
- **EpicGraphicView**: Signal-specific implementation tied to the Interpretation tab

Sources: [src/urh/ui/views/ZoomableGraphicView.py](), [src/urh/ui/views/SelectableGraphicView.py](), [src/urh/ui/views/EditableGraphicView.py](), [src/urh/ui/views/EpicGraphicView.py]()

### Component Interaction

The Signal View integrates with several other components in the URH system:

```mermaid
graph TD
    SignalTabController["SignalTabController"] --> SignalFrame["SignalFrame"]
    SignalFrame --> GVSignal["gvSignal (EpicGraphicView)"]
    SignalFrame --> GVSpectrogram["gvSpectrogram"]
    SignalFrame --> TxtEdProto["txtEdProto (TextEditProtocolView)"]
    GVSignal --> SceneManager["SceneManager"]
    GVSignal --> Signal["Signal"]
    GVSignal --> ProtocolAnalyzer["ProtocolAnalyzer"]
```

The Signal View is part of a SignalFrame, which contains multiple related views:
- The main signal visualization (EpicGraphicView)
- A spectrogram view for frequency analysis
- A protocol text view showing decoded data

Sources: [src/urh/controller/SignalTabController.py](), [src/urh/ui/ui_signal_frame.py:398-436](), [src/urh/ui/ui_signal_frame.py:444-459](), [src/urh/ui/ui_signal_frame.py:612-625]()

## View Modes and Visualization

The Signal View offers various display modes to examine signals from different perspectives:

### Available View Modes

| Mode | Description | UI Reference |
|------|-------------|-------------|
| Analog | Shows the raw signal amplitude over time | cbSignalView option |
| Demodulated | Shows the demodulated signal | cbSignalView option |
| Spectrogram | Displays frequency content over time | cbSignalView option |
| Protocol | Shows the interpreted bit/byte values | cbProtoView (Text, Hex, ASCII) |

The view mode can be selected using the Signal View dropdown in the UI:

```mermaid
graph TD
    SignalViewDropdown["cbSignalView Dropdown"] --> AnalogView["Analog View"]
    SignalViewDropdown --> DemodulatedView["Demodulated View"]
    SignalViewDropdown --> ProtocolView["Protocol View (cbProtoView)"]
    ProtocolView --> BitView["Bit View"]
    ProtocolView --> HexView["Hex View"]
    ProtocolView --> ASCIIView["ASCII View"]
    SignalViewDropdown --> SpectrogramView["Spectrogram View"]
```

The Signal View and Protocol View are closely connected - selections in one are automatically reflected in the other when the "Sync Selection" option is enabled.

Sources: [src/urh/ui/ui_signal_frame.py:187-200](), [src/urh/ui/ui_signal_frame.py:127-132]()

## Interactive Features

### Selection and Navigation

The Signal View supports several interaction methods:

1. **Selection**: Click and drag to select a portion of the signal
2. **Navigation**: 
   - Pan by holding Shift (or without Shift, depending on settings) and dragging
   - Zoom in/out using mouse wheel or zoom actions
   - Jump to specific positions using the spinbox controls

3. **Synchronization**: Selections can be synchronized between the signal view and protocol view

```mermaid
sequenceDiagram
    participant User
    participant SignalView
    participant ProtocolView
    
    User->>SignalView: Select region
    alt Sync enabled
        SignalView->>ProtocolView: Update selection
    end
    
    User->>SignalView: Right-click
    SignalView->>User: Show context menu
    
    User->>SignalView: Zoom in/out
    SignalView->>SignalView: Update view scale
```

Sources: [src/urh/ui/views/SelectableGraphicView.py:142-224](), [src/urh/ui/views/ZoomableGraphicView.py:97-130]()

### Editing Capabilities

The Signal View provides powerful editing features for manipulating signal data:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Copy | Copy selected signal region | EditableGraphicView.on_copy_action_triggered |
| Paste | Paste copied signal at cursor position | EditableGraphicView.on_paste_action_triggered |
| Delete | Remove selected signal region | EditableGraphicView.on_delete_action_triggered |
| Crop | Keep only the selected region | EditableGraphicView.on_crop_action_triggered |
| Mute | Set selected region to zero | EditableGraphicView.on_mute_action_triggered |
| Insert Sine | Insert a customizable sine wave | InsertSinePlugin |

These editing actions modify the underlying Signal object and are tracked in an undo stack, allowing users to undo/redo their changes.

Sources: [src/urh/ui/views/EditableGraphicView.py:278-342]()

### Context Menu

The Signal View provides a comprehensive context menu with options for manipulating the signal:

```mermaid
graph TD
    ContextMenu["Context Menu"] --> CopyAction["Copy selection"]
    ContextMenu --> PasteAction["Paste"]
    ContextMenu --> InsertSine["Insert sine wave..."]
    ContextMenu --> ZoomActions["Zoom actions"]
    ZoomActions --> ZoomIn["Zoom in"]
    ZoomActions --> ZoomOut["Zoom out"]
    ZoomActions --> ZoomSelection["Zoom selection"]
    ContextMenu --> EditActions["Edit actions"]
    EditActions --> DeleteSelection["Delete selection"]
    EditActions --> CropToSelection["Crop to selection"]
    EditActions --> MuteSelection["Mute selection"]
    EditActions --> CreateSignal["Create signal from selection"]
    ContextMenu --> NoiseAction["Set noise level from Selection"]
    ContextMenu --> UndoRedo["Undo/Redo"]
    ContextMenu --> SaveActions["Save actions"]
```

The context menu adapts based on whether a selection exists and which viewing mode is active.

Sources: [src/urh/ui/views/EditableGraphicView.py:143-231]()

## Insert Sine Wave Feature

The Signal View includes a plugin-based feature for inserting custom sine waves into signals:

```mermaid
graph TD
    InsertSineAction["Insert Sine Action"] --> InsertSineDialog["Insert Sine Dialog"]
    InsertSineDialog --> FrequencyParam["Frequency Parameter"]
    InsertSineDialog --> AmplitudeParam["Amplitude Parameter"]
    InsertSineDialog --> PhaseParam["Phase Parameter"]
    InsertSineDialog --> SampleRateParam["Sample Rate Parameter"]
    InsertSineDialog --> NumSamplesParam["Number of Samples"]
    InsertSineDialog --> SineWavePreview["Sine Wave Preview"]
    InsertSineDialog -- "OK" --> GenerateSineWave["Generate Sine Wave"]
    GenerateSineWave --> InsertIntoSignal["Insert Into Signal"]
```

This feature allows users to:
1. Specify frequency, amplitude, phase, and duration parameters
2. Preview the wave before insertion
3. Insert the generated sine wave at the cursor position

Sources: [src/urh/plugins/InsertSine/InsertSinePlugin.py](), [src/urh/plugins/InsertSine/insert_sine_dialog.ui]()

## Signal Information Display

The Signal View displays important signal information and allows changing parameters:

### Information Elements

| Information | Description | Control |
|-------------|-------------|---------|
| Signal Length | Total number of samples | lSamplesTotal label |
| Selection Size | Number of selected samples | lNumSelectedSamples label |
| View Range | Samples visible in current view | lSamplesInView label |
| Duration | Signal duration in time | lDuration label |
| RSSI | Received Signal Strength Indicator | labelRSSI label |
| Zoom Level | Current horizontal zoom factor | spinBoxXZoom spinbox |
| Y-Scale | Vertical amplitude scaling | sliderYScale slider |

### Configurable Parameters

| Parameter | Description | Control |
|-----------|-------------|---------|
| Noise Threshold | Noise cutoff value | spinBoxNoiseTreshold spinbox |
| Center Offset | DC offset correction | spinBoxCenterOffset spinbox |
| Center Spacing | Distance between thresholds | spinBoxCenterSpacing spinbox |
| Samples per Symbol | How many samples make one symbol | spinBoxSamplesPerSymbol spinbox |
| Error Tolerance | Allowed deviation | spinBoxTolerance spinbox |
| Modulation Type | ASK/FSK/PSK | cbModulationType combobox |
| Bits per Symbol | For higher-order modulations | spinBoxBitsPerSymbol spinbox |

Sources: [src/urh/ui/ui_signal_frame.py:512-607](), [src/urh/ui/ui_signal_frame.py:136-336]()

## Relationship with Signal Processing

The Signal View is the visual representation of the underlying signal processing:

```mermaid
graph TD
    Signal["Signal Class"] --> IQArray["IQ Data Array"]
    Signal --> ProtocolAnalyzer["Protocol Analyzer"]
    Signal --> Modulation["Modulation Parameters"]
    
    EpicGraphicView["Signal View (EpicGraphicView)"] --> Signal
    EpicGraphicView --> SceneManager["Scene Manager"]
    SceneManager --> Scene["Graphics Scene"]
    
    UserInteraction["User Interaction"] --> EpicGraphicView
    EpicGraphicView -- "Updates" --> Signal
    Signal -- "Visual Representation" --> EpicGraphicView
```

Changes made in the Signal View directly affect the underlying signal data, which in turn affects the protocol analysis. The synchronization between the visual representation and the underlying data is managed by the SceneManager.

Sources: [src/urh/ui/views/EpicGraphicView.py](), [src/urh/ui/painting/SceneManager.py]() (referenced in the code)

## API Integration

The Signal View provides several API hooks for integration with the rest of the URH system:

| Signal | Purpose |
|--------|---------|
| zoomed | Emitted when the view scale changes |
| selection_width_changed | Emitted when selection width changes |
| sel_area_start_end_changed | Emitted when selection boundaries change |
| save_clicked | Emitted when user clicks save |
| create_clicked | Emitted when creating a new signal from selection |
| set_noise_clicked | Emitted to set noise threshold from selection |

These signals allow other components to react to changes in the Signal View and maintain synchronization with other parts of the application.

Sources: [src/urh/ui/views/ZoomableGraphicView.py:15](), [src/urh/ui/views/SelectableGraphicView.py:13-16](), [src/urh/ui/views/EpicGraphicView.py:16](), [src/urh/ui/views/EditableGraphicView.py:15-19]()

## Performance Considerations

The Signal View implements several optimizations to maintain performance when dealing with large signals:

1. **Minimal redraws**: Only the visible portion of the signal is rendered
2. **Throttled updates**: Redraw events are throttled using timers
3. **Optimized graphics**: Qt optimization flags are used for efficient rendering
4. **Memory management**: Signal data is accessed directly rather than copied when possible

Sources: [src/urh/ui/views/ZoomableGraphicView.py:178-193](), [src/urh/ui/ui_signal_frame.py:417-435]()

---

# Page: Analysis View

# Analysis View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/urh/controller/CompareFrameController.py](src/urh/controller/CompareFrameController.py)
- [src/urh/models/LabelValueTableModel.py](src/urh/models/LabelValueTableModel.py)
- [src/urh/models/PLabelTableModel.py](src/urh/models/PLabelTableModel.py)
- [src/urh/signalprocessing/ChecksumLabel.py](src/urh/signalprocessing/ChecksumLabel.py)
- [src/urh/signalprocessing/FieldType.py](src/urh/signalprocessing/FieldType.py)
- [src/urh/signalprocessing/MessageType.py](src/urh/signalprocessing/MessageType.py)
- [src/urh/signalprocessing/ProtocoLabel.py](src/urh/signalprocessing/ProtocoLabel.py)
- [src/urh/ui/views/LabelValueTableView.py](src/urh/ui/views/LabelValueTableView.py)
- [src/urh/ui/views/ProtocolTableView.py](src/urh/ui/views/ProtocolTableView.py)

</details>



The Analysis View is the primary component of URH where users analyze and interpret decoded protocol data. After decoding signals in the [Signal View](#7.2), you use the Analysis View to organize messages, define message types, create protocol labels, and analyze field values.

## Overview

The Analysis View provides a structured environment for protocol analysis with four main panels:
- Protocol Table showing decoded messages
- Protocol Tree organizing messages by group
- Message Type table for defining message templates 
- Label Value table for analyzing field values

These components work together to help detect patterns in wireless protocols and extract meaningful semantics from raw data.

```mermaid
graph TD
    subgraph "Analysis View Components"
        ProtocolTable["Protocol Table"]
        ProtocolTree["Protocol Tree"]
        MessageTypeTable["Message Type Table"]
        LabelValueTable["Label Value Table"]
        
        ProtocolTable -.-> MessageTypeTable
        ProtocolTable -.-> LabelValueTable
        ProtocolTree -.-> ProtocolTable
    end
    
    subgraph "Domain Objects"
        ProtocolAnalyzer["Protocol Analyzer"]
        Message["Message"]
        MessageType["MessageType"]
        ProtocolLabel["ProtocolLabel"]
        FieldType["FieldType"]
        
        ProtocolAnalyzer -->|"contains"| Message
        MessageType -->|"contains"| ProtocolLabel
        Message -->|"has"| MessageType
        ProtocolLabel -->|"has"| FieldType
    end
    
    ProtocolTable -->|"displays"| ProtocolAnalyzer
    ProtocolTree -->|"organizes"| ProtocolAnalyzer
    MessageTypeTable -->|"manages"| MessageType
    LabelValueTable -->|"shows values of"| ProtocolLabel
```

Sources:
- [src/urh/controller/CompareFrameController.py:54-131]()
- [src/urh/signalprocessing/MessageType.py:16-42]()
- [src/urh/signalprocessing/ProtocoLabel.py:11-17]()

## Controller Architecture

The Analysis View is managed by the `CompareFrameController` class, which orchestrates interactions between the UI components and the underlying data models.

```mermaid
classDiagram
    class CompareFrameController {
        +proto_analyzer: ProtocolAnalyzer
        +protocol_model: ProtocolTableModel
        +proto_tree_model: ProtocolTreeModel
        +message_type_table_model: MessageTypeTableModel
        +label_value_model: LabelValueTableModel
        +active_message_type: MessageType
        +set_decoding()
        +add_protocol()
        +add_protocol_label()
        +add_message_type()
        +search()
        +align_messages()
    }
    
    class ProtocolTableView {
        +selected_messages
        +show_interpretation_clicked
        +protocol_view_change_clicked
        +selection_changed
        +edit_label_triggered
        +create_label_triggered
        +messagetype_selected
    }
    
    class LabelValueTableView {
        +edit_label_action_triggered
        +configure_field_types_action_triggered
    }
    
    CompareFrameController --> ProtocolTableView: controls
    CompareFrameController --> LabelValueTableView: controls
    CompareFrameController --> "MessageTypeTableModel": updates
    CompareFrameController --> "LabelValueTableModel": updates
    CompareFrameController --> "ProtocolTreeModel": updates
```

Sources:
- [src/urh/controller/CompareFrameController.py:55-65]()
- [src/urh/controller/CompareFrameController.py:128-147]()
- [src/urh/ui/views/ProtocolTableView.py:13-25]()
- [src/urh/ui/views/LabelValueTableView.py:14-17]()

## Key Objects

### Protocol Analyzer

The `ProtocolAnalyzer` is the central object that contains protocol messages and provides analysis methods:

- Acts as a container for decoded messages
- Maintains message types for the protocol
- Allows for operations like aligning messages and searching for patterns

### Message Type

A `MessageType` defines a template for messages with a specific structure:

- Contains a list of protocol labels defining message fields
- Can be assigned to messages manually or automatically through rules
- Enables identification and categorization of similar messages

```mermaid
classDiagram
    class MessageType {
        +name: string
        +show: Qt.CheckState
        +id: string
        +assigned_by_ruleset: bool
        +ruleset: Ruleset
        +add_protocol_label()
        +add_label()
        +change_field_type_of_label()
        +checksum_labels: list
    }
    
    class ProtocolLabel {
        +name: string
        +start: int
        +end: int
        +color_index: int
        +apply_decoding: bool
        +show: Qt.CheckState
        +field_type: FieldType
        +display_format_index: int
        +display_bit_order_index: int
    }
    
    class ChecksumLabel {
        +data_ranges: list
        +category: Category
        +checksum: GenericCRC
        +calculate_checksum()
        +calculate_checksum_for_message()
    }
    
    MessageType "1" *-- "many" ProtocolLabel: contains
    ProtocolLabel <|-- ChecksumLabel: extends
```

Sources:
- [src/urh/signalprocessing/MessageType.py:16-42]()
- [src/urh/signalprocessing/ProtocoLabel.py:11-40]()
- [src/urh/signalprocessing/ChecksumLabel.py:12-39]()

### Protocol Label

A `ProtocolLabel` defines a field in a message:

- Has a name, start and end position, and color
- Associated with a field type (preamble, address, data, etc.)
- Can display values in different formats (binary, hex, ASCII, decimal)
- Can be set to show/hide in the UI

### Field Type

A `FieldType` defines the semantic function of a protocol label:

| Function | Description | Default Display |
|----------|-------------|-----------------|
| PREAMBLE | Signal synchronization pattern | Binary |
| SYNC | Message synchronization pattern | Binary |
| LENGTH | Length field | Decimal |
| SRC_ADDRESS | Source address | Hex |
| DST_ADDRESS | Destination address | Hex |
| SEQUENCE_NUMBER | Message sequence number | Decimal |
| TYPE | Message type identifier | Binary |
| DATA | Payload data | Binary |
| CHECKSUM | Data integrity field | Hex |
| CUSTOM | User-defined field | Binary |

Sources:
- [src/urh/signalprocessing/FieldType.py:8-23]()
- [src/urh/signalprocessing/FieldType.py:28-41]()

## UI Components

### Protocol Table

The Protocol Table displays decoded messages with the following features:

- View messages in different formats (binary, hex, ASCII)
- Select messages for further analysis
- Hide or show specific rows
- Mark reference messages for comparison
- Right-click menu for context-specific actions

### Protocol Tree

The Protocol Tree provides a hierarchical organization of protocols:

- Organize protocols into logical groups
- Enable/disable display of specific protocols
- Drag and drop to reorganize protocols

### Message Type Table

The Message Type Table manages the defined message types:

- Create, edit, and delete message types
- Configure automatic message type assignment rules
- Apply message types to selected messages

### Label Value Table

The Label Value Table shows the values of protocol labels for selected messages:

- View label values in different formats
- Edit label properties (name, color, display format)
- Configure field types for labels
- Show/hide individual labels

```mermaid
flowchart TD
    subgraph "Data Flow in Analysis View"
        A["Import Protocol/Signal"] --> B["View in Protocol Table"]
        B --> C["Define Message Types"]
        C --> D["Create Protocol Labels"]
        D --> E["Analyze Label Values"]
        E --> F["Export Protocol"]
        
        B --> G["Search/Filter"]
        G --> B
        
        B --> H["Select Message"]
        H --> I["View Label Values"]
        
        C --> J["Auto-Assign Message Types"]
        J --> B
    end
```

Sources:
- [src/urh/controller/CompareFrameController.py:681-782]()
- [src/urh/ui/views/ProtocolTableView.py:72-218]()
- [src/urh/ui/views/LabelValueTableView.py:64-90]()

## Common Operations

### Adding Protocol Labels

Protocol labels define fields within a message:

1. Select a range of bits in the Protocol Table
2. Right-click and select "Create Label" or use the label editor
3. Configure the label properties (name, color, field type)
4. The label is added to the current message type

The `CompareFrameController` manages this through the `add_protocol_label` method, which:
- Converts selection to bit indices
- Creates a new `ProtocolLabel` with specified properties
- Adds the label to the current message type

Sources:
- [src/urh/controller/CompareFrameController.py:619-659]()

### Defining Message Types

Message types are templates that define the structure of similar messages:

1. Create a new message type through the Message Type Table
2. Add labels to define the message structure
3. Assign messages to the message type manually or automatically

Sources:
- [src/urh/controller/CompareFrameController.py:661-674]()
- [src/urh/signalprocessing/MessageType.py:174-207]()

### Searching and Filtering

The search functionality helps locate specific patterns:

1. Enter a search pattern in the search field
2. Choose search mode (search, select all, filter, align)
3. Navigate through search results or filter the view

The search function can:
- Highlight all occurrences of a pattern
- Filter the view to show only matching messages
- Align messages based on the search pattern

Sources:
- [src/urh/controller/CompareFrameController.py:866-970]()

### Applying Decodings

Different decodings can be applied to interpret binary data:

1. Select messages to apply decoding
2. Choose a decoding from the dropdown menu
3. The messages are updated with the new decoding

This affects how protocol data is displayed and interpreted.

Sources:
- [src/urh/controller/CompareFrameController.py:445-506]()

## Working with Checksums

The Analysis View provides special support for checksum fields:

- `ChecksumLabel` extends `ProtocolLabel` with checksum-specific functionality
- Checksums can be calculated based on specified data ranges
- The UI displays valid/invalid checksums with visual feedback

This allows for validation of message integrity and reverse engineering of checksum algorithms.

Sources:
- [src/urh/signalprocessing/ChecksumLabel.py:12-39]()
- [src/urh/models/LabelValueTableModel.py:130-136]()

## Conclusion

The Analysis View is the heart of protocol analysis in URH, providing a powerful set of tools for:
- Organizing and visualizing protocol messages
- Defining message structures through message types and labels
- Analyzing field values and patterns
- Validating checksums and other protocol elements

By working with these tools, users can effectively reverse engineer unknown wireless protocols and develop a deep understanding of their structure and operation.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [data/release.py](data/release.py)
- [setup.py](setup.py)
- [src/urh/dev/native/ExtensionHelper.py](src/urh/dev/native/ExtensionHelper.py)
- [src/urh/dev/native/lib/csdrplay.pxd](src/urh/dev/native/lib/csdrplay.pxd)
- [src/urh/dev/native/lib/sdrplay.pyx](src/urh/dev/native/lib/sdrplay.pyx)
- [src/urh/version.py](src/urh/version.py)
- [tests/__init__.py](tests/__init__.py)

</details>



## Introduction

This guide provides technical information for developers who want to contribute to the Universal Radio Hacker (URH) project. It covers the development environment setup, build system, native extension development, testing procedures, and release process.

For general information about URH and its capabilities, see [Universal Radio Hacker Overview](#1).

## Development Environment Setup

To develop for URH, you need the following prerequisites:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Python | 3.4+ | Python 3.4 or higher is required [setup.py:5-9]() |
| Cython | Latest | Required for building extensions [setup.py:44-51]() |
| NumPy | <2.0.0 | Required for signal processing [setup.py:145]() |
| PyQt5 | Latest | Required for the GUI [setup.py:146-152]() |
| C/C++ Compiler | Platform-specific | Required for native extensions |

### Setup Steps

1. Clone the repository
2. Install development dependencies with `pip install -e .`
3. Build native extensions with `python setup.py build_ext --inplace`

Sources: [setup.py](), [src/urh/dev/native/ExtensionHelper.py]()

## Project Structure

URH follows a modular architecture with specific directories for different components:

```mermaid
graph TB
    src["src/"] --> urh["urh/"]
    urh --> controllers["controllers/"]
    urh --> ui["ui/"]
    urh --> dev["dev/"]
    urh --> signalprocessing["signalprocessing/"]
    urh --> cythonext["cythonext/"]
    urh --> plugins["plugins/"]
    
    dev --> native["native/"]
    native --> lib["lib/"]
    
    ui --> views["views/"]
    ui --> delegates["delegates/"]
    ui --> actions["actions/"]
    
    cythonext --> perfExt["Performance-critical extensions (.pyx)"]
    lib --> deviceExt["Device extensions (.pyx/.pxd)"]
```

Sources: [setup.py:33-41](), [.gitignore:12-36]()

## Build System

URH uses setuptools and Cython to build the package, with special handling for native device extensions.

### Build Process Overview

```mermaid
flowchart TD
    setup["setup.py"] -->|"Defines build process"| getExt["get_extensions()"]
    getExt --> extHelper["ExtensionHelper"]
    extHelper -->|"Detects SDR libraries"| cythonize["cythonize()"]
    cythonize -->|"Converts .pyx to C/C++"| build["Build Extensions"]
    
    getPackages["get_packages()"] --> setup
    getPackageData["get_package_data()"] --> setup
```

The build process:
1. Detects Python environment
2. Identifies Cython extensions in `src/urh/cythonext/` [setup.py:100-105]()
3. Uses `ExtensionHelper` to detect available SDR libraries [setup.py:117-121]()
4. Compiles all extensions with appropriate compiler directives [setup.py:128-132]()
5. Packages everything for installation

Sources: [setup.py:63-132]()

## Native Extensions

URH uses two types of Cython extensions:
1. Performance-critical signal processing extensions in `src/urh/cythonext/`
2. Native device interfaces in `src/urh/dev/native/lib/`

### Device Extension Architecture

```mermaid
classDiagram
    class ExtensionHelper {
        +USE_RELATIVE_PATHS
        +COMPILER_DIRECTIVES
        +DEVICES
        +get_device_extensions_and_extras()
        +get_device_extras()
        +get_device_extension()
        +perform_health_check()
    }
    
    class setup {
        +get_extensions()
        +build_ext
    }
    
    class Device {
        +setup_device()
        +shutdown_device()
        +device_receive()
        +device_send()
    }
    
    ExtensionHelper --> setup : provides extensions
    ExtensionHelper --> Device : builds interfaces for
    
    Device <|-- RTLSDRDevice
    Device <|-- HackRFDevice
    Device <|-- BladeRFDevice
    Device <|-- AirSpyDevice
    Device <|-- SDRPlayDevice
    Device <|-- PlutoSDRDevice
```

### Developing Device Extensions

To create an extension for a new SDR device:

1. Define the device in `DEVICES` dictionary in `ExtensionHelper.py` [src/urh/dev/native/ExtensionHelper.py:22-51]()
2. Create a `.pxd` file with C function declarations (like `csdrplay.pxd`)
3. Create a `.pyx` file with Python wrapper code (like `sdrplay.pyx`)
4. The extension will be automatically detected and built if the corresponding library is found

Sources: [src/urh/dev/native/ExtensionHelper.py](), [src/urh/dev/native/lib/sdrplay.pyx](), [src/urh/dev/native/lib/csdrplay.pxd]()

## Testing

URH uses pytest for testing. The test directory is automatically included in the Python path for importing URH modules:

```python
# From tests/__init__.py
import os
import sys

f = os.readlink(__file__) if os.path.islink(__file__) else __file__
path = os.path.realpath(os.path.join(f, "..", "..", "src"))

if path not in sys.path:
    sys.path.insert(0, path)
```

### Running Tests

To run all tests:
```
pytest
```

To run specific tests:
```
pytest tests/test_specific_module.py
```

Sources: [tests/__init__.py]()

## Release Process

URH follows a systematic release process defined in `data/release.py`.

### Release Flow

```mermaid
flowchart TD
    start["Start Release"] -->|"Call cleanup()"| clean["Clean temporary files"]
    clean -->|"Call release()"| check["Check current branch"]
    check -->|"Must be master"| ver["Increment version number"]
    ver -->|"Update src/urh/version.py"| commit["Commit version change"]
    commit --> push["Push to GitHub"]
    push --> tag["Create new version tag"]
    tag --> pushTag["Push tag to GitHub"]
    pushTag --> docker["Build Docker images"]
    docker --> pushDocker["Push Docker images"]
```

The release process:
1. Cleans temporary files [data/release.py:9-24]()
2. Ensures release is from master branch [data/release.py:36-44]()
3. Creates a marker file to indicate release mode [data/release.py:46]()
4. Increments version number [data/release.py:48-62]()
5. Commits and pushes changes [data/release.py:64-69]()
6. Creates and pushes a new version tag [data/release.py:71-81]()
7. Builds and pushes Docker images [data/release.py:85-101]()

Version number format: `MAJOR.MINOR.PATCH` (e.g., `2.9.8`) [src/urh/version.py:1]()

Sources: [data/release.py](), [src/urh/version.py]()

## Native Extension Development Details

The extension development process involves working with Cython to interface with C libraries. 

### Extension Development Workflow

```mermaid
flowchart LR
    req["Identify SDR requirement"] --> detect["Add to ExtensionHelper.DEVICES"]
    detect --> header["Create .pxd for C declarations"]
    header --> wrapper["Create .pyx Python wrapper"]
    wrapper --> test["Test with perform_health_check()"]
    
    subgraph "Device Dict Configuration"
        device["DEVICES entry"] --> lib["lib: Library name"]
        device --> func["test_function: Availability function"]
        device --> extras["extras: Optional features"]
        device --> api["api_version_check_code: Version detection"]
    end
```

### Platform-Specific Considerations

URH handles different platforms with specific compiler flags:

```python
if sys.platform == "win32":
    OPEN_MP_FLAG = "/openmp"
    NO_NUMPY_WARNINGS_FLAG = ""
elif sys.platform == "darwin":
    OPEN_MP_FLAG = ""  # no OpenMP support in default Mac OSX compiler
    NO_NUMPY_WARNINGS_FLAG = "-Wno-#warnings"
else:
    OPEN_MP_FLAG = "-fopenmp"
    NO_NUMPY_WARNINGS_FLAG = "-Wno-cpp"
```

Sources: [src/urh/dev/native/ExtensionHelper.py:22-56](), [setup.py:23-31]()

## Contribution Guidelines

URH is licensed under the GNU General Public License v3.

### Contribution Process

1. Fork the repository on GitHub
2. Create a feature branch
3. Implement your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Coding Standards

- Follow existing code structure and style
- Document public functions and classes
- Write tests for new features
- Use type hints where appropriate

Sources: [LICENSE]()

## Extension Health Check

URH provides a function to verify the health of compiled extensions:

```python
# From ExtensionHelper.py
def perform_health_check() -> str:
    result = []
    for device in sorted(DEVICES.keys()):
        try:
            _ = import_module("urh.dev.native.lib." + device)
            result.append(device + " -- OK")
        except ImportError as e:
            result.append(device + " -- ERROR: " + str(e))

    return "\n".join(result)
```

This function can be useful for debugging extension issues on different platforms.

Sources: [src/urh/dev/native/ExtensionHelper.py:287-296]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/black.yml](.github/workflows/black.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/make_manylinux_wheels.sh](data/make_manylinux_wheels.sh)
- [data/manylinux.Dockerfile](data/manylinux.Dockerfile)
- [setup.py](setup.py)
- [src/urh/dev/native/ExtensionHelper.py](src/urh/dev/native/ExtensionHelper.py)
- [src/urh/dev/native/lib/csdrplay.pxd](src/urh/dev/native/lib/csdrplay.pxd)
- [src/urh/dev/native/lib/sdrplay.pyx](src/urh/dev/native/lib/sdrplay.pyx)
- [tests/__init__.py](tests/__init__.py)

</details>



This page documents the build system for Universal Radio Hacker (URH), explaining how to build URH from source and the internal mechanisms used during the build process. For information about URH's native extensions and how to develop them, see [Native Extensions](#8.2).

## Overview

The URH build system uses Python's setuptools with customizations for handling device-specific native extensions. It supports building across multiple platforms (Windows, macOS, Linux) and creates various distribution formats including Python wheels, installers, and standalone applications.

```mermaid
flowchart TD
    subgraph "Core Build Components"
        setuppy["setup.py<br>Main Build Configuration"]
        exthelper["ExtensionHelper<br>Device Support Detection"]
        cythonext["Cython Extensions<br>Performance-Critical Code"]
    end
    
    subgraph "Build Inputs"
        pycode["Python Code"]
        cython["Cython Sources"]
        devicelibs["SDR Device Libraries"]
    end
    
    subgraph "Build Outputs"
        wheels["Python Wheels (.whl)"]
        exeinst["Windows Installer (.exe)"]
        dmgimg["macOS Disk Image (.dmg)"]
        sdist["Source Distribution (.tar.gz)"]
    end
    
    pycode --> setuppy
    cython --> cythonext
    devicelibs --> exthelper
    
    setuppy --> exthelper
    exthelper --> cythonext
    cythonext --> wheels
    setuppy --> wheels
    setuppy --> sdist
    wheels --> exeinst
    wheels --> dmgimg
```

Sources: [setup.py](), [src/urh/dev/native/ExtensionHelper.py]()

## Build Dependencies

To build URH from source, you need:

| Dependency | Purpose | Required/Optional |
|------------|---------|------------------|
| Python 3.4+ | Runtime environment | Required |
| setuptools | Build system | Required |
| Cython | Extension compilation | Required |
| numpy | Core dependency (arrays, math) | Required |
| PyQt5 | GUI framework | Required for GUI |
| C/C++ compiler | Compiling native extensions | Required |
| SDR device libraries | Native device support | Optional |

For optimal functionality, you should install the development libraries for any SDR devices you want to use.

Sources: [setup.py:145-152](), [README.md:47-57]()

## Extension Building Process

URH's build system automatically detects and builds native extensions for supported SDR devices. The process is handled primarily by the `ExtensionHelper` module.

```mermaid
flowchart TD
    setup["Setup Process Starts"] --> argCheck["Check Command Line Arguments<br>--with-device / --without-device"]
    argCheck --> |"For each device in DEVICES"| libCheck["Check If Device Library Available<br>compiler_has_function()"]
    libCheck --> |"Library found"| apiCheck["Check API Version<br>check_api_version()"]
    libCheck --> |"Library not found"| skipDev["Skip device support"]
    apiCheck --> extGen["Generate Extension<br>get_device_extension()"]
    extGen --> extras["Add compile-time<br>environment variables"]
    extras --> cythonize["Pass to cythonize()"]
    
    subgraph "Supported Devices"
        airspy["AirSpy"]
        bladerf["BladeRF"]
        hackrf["HackRF"]
        limesdr["LimeSDR"]
        plutosdr["PlutoSDR"]
        rtlsdr["RTL-SDR"]
        usrp["USRP"]
        sdrplay["SDRplay"]
    end
```

Sources: [src/urh/dev/native/ExtensionHelper.py:130-201](), [setup.py:100-133]()

### Device Library Detection

The `compiler_has_function()` method works by:
1. Creating a temporary C file that calls the library's test function
2. Attempting to compile and link against the device library
3. Determining success based on compilation result

This approach ensures that only supported libraries are included in the build.

Sources: [src/urh/dev/native/ExtensionHelper.py:59-93]()

## Building From Source

### Basic Build

To build and install URH from source:

```bash
# Clone the repository
git clone https://github.com/jopohl/urh/
cd urh

# Install
python setup.py install
```

This process will:
1. Detect available SDR libraries on your system
2. Build Cython extensions for core functionality
3. Build device-specific extensions where possible
4. Install Python modules and package data

Sources: [README.md:96-106]()

### Running Without Installation

You can run URH directly from source without installation:

```bash
git clone https://github.com/jopohl/urh/
cd urh/src/urh
./main.py
```

On first use, the C++ extensions will be automatically built.

Sources: [README.md:85-94]()

## Platform-Specific Considerations

### Windows

On Windows, the build system:
- Uses `/openmp` compiler flag for parallel processing
- Packages required DLLs in release mode
- Can build a Windows installer using PyInstaller and Inno Setup

```bash
# Build Windows installer
python data/pyinstaller_helper.py
iscc /dMyAppVersion=VERSION /dArch=ARCHITECTURE data/inno.iss
```

Sources: [setup.py:23-26](), [.github/workflows/ci.yml:126-133]()

### macOS

On macOS, the build system:
- Checks Homebrew and Macports paths for libraries
- Has no OpenMP support in the default compiler
- Can build a DMG disk image for distribution

```bash
# Build macOS DMG
cp data/pyinstaller_macos.spec urh.spec
pyinstaller --clean --distpath ./pyinstaller --workpath ./urh_build urh.spec
hdiutil create -volname Universal.Radio.Hacker -srcfolder pyinstaller/main.app -ov -format UDZO dist/Universal.Radio.Hacker-VERSION.dmg
```

Sources: [setup.py:27-28](), [.github/workflows/ci.yml:142-152]()

### Linux

On Linux, the build system:
- Uses `-fopenmp` flag for parallel processing
- Can build manylinux wheels for PyPI distribution
- Supports automatic detection of system-installed SDR libraries

Sources: [setup.py:29-31](), [.github/workflows/ci.yml:110-116]()

## Building Distribution Packages

### Python Wheels

Standard wheels can be built with:

```bash
python setup.py bdist_wheel
```

For Linux, manylinux wheels provide better compatibility:

```mermaid
flowchart LR
    start["Build Process"] --> docker["Docker manylinux Container<br>With SDR Libraries"]
    docker --> pyenv["Python Environment Setup"]
    pyenv --> build["Build Extensions"]
    build --> wheel["Create Wheels"]
    wheel --> audit["Auditwheel Repair<br>Bundle Dependencies"]
    audit --> dist["Distribution Wheels"]
```

Sources: [.github/workflows/ci.yml:110-116](), [data/make_manylinux_wheels.sh]()

### Continuous Integration

URH uses GitHub Actions for CI/CD:

```mermaid
flowchart TD
    trigger["Repository Event<br>Push/PR/Tag"] --> matrix["Build Matrix<br>OS + Python Versions"]
    matrix --> setup["Set Up Python Environment"]
    setup --> deps["Install Dependencies"]
    deps --> extensions["Build Cython Extensions"]
    
    extensions --> buildOutputs["Generate Build Outputs"]
    
    buildOutputs --> linuxBuild["Linux:<br>manylinux wheels + sdist"]
    buildOutputs --> winBuild["Windows:<br>Wheel + Installer"]
    buildOutputs --> macBuild["macOS:<br>Wheel + DMG"]
    
    linuxBuild --> test["Run Tests"]
    winBuild --> test
    macBuild --> test
    
    test --> |"If tagged release"| publish["Publish:<br>GitHub Release + PyPI"]
```

The CI workflow ensures builds work across platforms and automatically publishes releases.

Sources: [.github/workflows/ci.yml]()

## Advanced Build Options

### Device-Specific Options

You can control which device extensions are built:

```bash
# Force inclusion of HackRF support
python setup.py build --with-hackrf

# Exclude RTL-SDR support
python setup.py build --without-rtlsdr
```

These options are processed in the `ExtensionHelper` when determining which extensions to build.

Sources: [src/urh/dev/native/ExtensionHelper.py:157-169]()

### Custom Library Paths

For non-standard library locations:

```bash
# Specify library directories
python setup.py build -L /path/to/libs

# Specify include directories  
python setup.py build -I /path/to/headers
```

Sources: [src/urh/dev/native/ExtensionHelper.py:302-310]()

## Package Structure

The build system organizes URH into several package components:

| Component | Location | Purpose |
|-----------|----------|---------|
| Core Python modules | `src/urh/` | Main application functionality |
| Cython extensions | `src/urh/cythonext/` | Performance-critical code |
| Device extensions | `src/urh/dev/native/lib/` | SDR device interfaces |
| UI components | `src/urh/ui/` | Interface elements |
| Plugins | `src/urh/plugins/` | Extensibility system |

Sources: [setup.py:74-84](), [setup.py:87-97]()

## Health Check

After building, you can verify if device extensions were built correctly:

```python
from urh.dev.native.ExtensionHelper import perform_health_check
print(perform_health_check())
```

This will output a list of all devices and whether their extensions were built successfully.

Sources: [src/urh/dev/native/ExtensionHelper.py:287-296]()

## Distribution Specifics

### Release Mode

When building in release mode (detected by a temporary file), additional optimizations occur:
- On Windows, DLLs are packaged with the distribution
- PyQt5 is included as a required dependency

Sources: [setup.py:41](), [setup.py:94-96](), [setup.py:146-152]()

### Manylinux Build

The manylinux build uses a custom Docker container with:
- All required SDR development libraries preinstalled
- Build scripts for multiple Python versions
- auditwheel to repair and bundle dependencies

Sources: [data/manylinux.Dockerfile](), [data/make_manylinux_wheels.sh]()

---

# Page: Native Extensions

# Native Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)
- [src/urh/dev/native/AirSpy.py](src/urh/dev/native/AirSpy.py)
- [src/urh/dev/native/ExtensionHelper.py](src/urh/dev/native/ExtensionHelper.py)
- [src/urh/dev/native/LimeSDR.py](src/urh/dev/native/LimeSDR.py)
- [src/urh/dev/native/SendConfig.py](src/urh/dev/native/SendConfig.py)
- [src/urh/dev/native/lib/climesdr.pxd](src/urh/dev/native/lib/climesdr.pxd)
- [src/urh/dev/native/lib/csdrplay.pxd](src/urh/dev/native/lib/csdrplay.pxd)
- [src/urh/dev/native/lib/limesdr.pyx](src/urh/dev/native/lib/limesdr.pyx)
- [src/urh/dev/native/lib/sdrplay.pyx](src/urh/dev/native/lib/sdrplay.pyx)
- [tests/__init__.py](tests/__init__.py)

</details>



## Purpose and Scope

This document explains the native extension system in URH, which provides high-performance interfaces to Software Defined Radio (SDR) hardware devices. Native extensions are implemented using Cython to create compiled C/C++ modules that efficiently interact with device-specific libraries.

For information about using these devices in URH, see [Device Abstraction Layer](#3).

Sources: [src/urh/dev/native/ExtensionHelper.py](), [setup.py]()

## Overview of the Native Extension System

URH's native extensions are a critical component that enables communication with various SDR hardware. The system is designed with the following goals:

1. **Performance**: Cython-compiled code for efficient data processing
2. **Flexibility**: Support for multiple SDR hardware vendors
3. **Dynamic detection**: Automatic identification of available device libraries
4. **Consistent API**: Unified interface for all supported devices

```mermaid
flowchart TD
    subgraph "Build Process"
        setuppy["setup.py"]
        extensionHelper["ExtensionHelper"]
        cythonize["Cython Build"]
        
        setuppy --> |"uses"| extensionHelper
        extensionHelper --> |"configures"| cythonize
        cythonize --> |"compiles"| compiledExtensions["Compiled Extensions (.so/.dll)"]
    end
    
    subgraph "Native Device Support"
        airspy["airspy.pyx"]
        hackrf["hackrf.pyx"]
        limesdr["limesdr.pyx"]
        rtlsdr["rtlsdr.pyx"]
        plutosdr["plutosdr.pyx"]
        sdrplay["sdrplay.pyx"]
        usrp["usrp.pyx"]
        bladerf["bladerf.pyx"]
    end
    
    extensionHelper --> |"detects available libs"| nativeDeviceSupport["Native Device Support"]
    
    subgraph "Device Abstraction"
        Device["Device.py (Base Class)"]
        AirSpyDevice["AirSpy.py"]
        LimeSDRDevice["LimeSDR.py"]
        OtherDevices["Other Device Classes"]
        
        Device --> AirSpyDevice
        Device --> LimeSDRDevice
        Device --> OtherDevices
    end
    
    compiledExtensions --> |"imported by"| Device
```

Sources: [setup.py:99-133](), [src/urh/dev/native/ExtensionHelper.py:22-50]()

## Architecture Components

### Extension Helper

The `ExtensionHelper` module is the core of the native extension system. It provides utilities for:

1. Detecting available device libraries on the system
2. Configuring build options for each supported device
3. Generating the appropriate Extension objects for Cython compilation
4. Determining device-specific features and capabilities

```mermaid
classDiagram
    class ExtensionHelper {
        +USE_RELATIVE_PATHS: bool
        +COMPILER_DIRECTIVES: dict
        +DEVICES: dict
        +compiler_has_function()
        +check_api_version()
        +get_device_extensions_and_extras()
        +get_device_extras()
        +get_device_extension()
        +perform_health_check()
    }
    
    class DEVICES {
        +airspy: dict
        +bladerf: dict
        +hackrf: dict
        +limesdr: dict
        +plutosdr: dict
        +rtlsdr: dict
        +usrp: dict
        +sdrplay: dict
    }
    
    ExtensionHelper --> DEVICES
```

Sources: [src/urh/dev/native/ExtensionHelper.py:9-140]()

### Device Configuration Dictionary

Each supported device has an entry in the `DEVICES` dictionary with configuration details:

```python
DEVICES = {
    "airspy": {"lib": "airspy", "test_function": "open"},
    "bladerf": {
        "lib": "bladeRF", 
        "test_function": "bladerf_open",
        "api_header_include": "libbladeRF.h",
        "api_version_check_code": "..."
    },
    "hackrf": {
        "lib": "hackrf",
        "test_function": "hackrf_init",
        "extras": {"HACKRF_MULTI_DEVICE_SUPPORT": "hackrf_open_by_serial"},
    },
    # Additional devices...
}
```

The configuration specifies:
- The name of the library to link against
- A test function to check for library availability
- Optional API version check code
- Additional capabilities to detect

Sources: [src/urh/dev/native/ExtensionHelper.py:22-56]()

### Cython Device Extensions

Each supported SDR device has a corresponding Cython extension that wraps the device's native library. These extensions are located in `src/urh/dev/native/lib/` and follow a consistent pattern:

1. A `.pyx` file containing the Cython implementation (e.g., `limesdr.pyx`)
2. A `.pxd` file declaring the external C functions (e.g., `climesdr.pxd`)

The Cython extensions provide a Python-accessible API to the underlying C libraries, handling data conversion and memory management.

```mermaid
graph TD
    subgraph "LimeSDR Extension"
        limesdrPyx["limesdr.pyx"] -->|"imports"| climesdrPxd["climesdr.pxd"]
        climesdrPxd -->|"declares"| limesuiteLib["LimeSuite Library (C)"]
    end
    
    subgraph "SDRPlay Extension"
        sdrplayPyx["sdrplay.pyx"] -->|"imports"| csdrplayPxd["csdrplay.pxd"]
        csdrplayPxd -->|"declares"| mirsdrLib["mirsdrapi-rsp Library (C)"]
    end
    
    subgraph "Other Extensions"
        otherPyx["device.pyx"] -->|"imports"| otherPxd["cdevice.pxd"]
        otherPxd -->|"declares"| deviceLib["Device Library (C)"]
    end
```

Sources: [src/urh/dev/native/lib/limesdr.pyx](), [src/urh/dev/native/lib/climesdr.pxd](), [src/urh/dev/native/lib/sdrplay.pyx](), [src/urh/dev/native/lib/csdrplay.pxd]()

## Build Process

### Extension Detection and Configuration

During the build process, URH dynamically detects which device libraries are available on the system and configures the build accordingly:

1. `setup.py` calls `ExtensionHelper.get_device_extensions_and_extras()`
2. For each supported device, the helper checks if the required libraries are available
3. Extensions are only built for available devices
4. Command-line options allow forcing or disabling specific extensions

```mermaid
flowchart TD
    setupPy["setup.py"] -->|"calls"| getExtensions["get_extensions()"]
    getExtensions -->|"calls"| helperGetExtensions["ExtensionHelper.get_device_extensions_and_extras()"]
    
    helperGetExtensions -->|"for each device"| checkDevice["Check if device library is available"]
    checkDevice -->|"if available"| addExtension["Add to extensions list"]
    checkDevice -->|"if unavailable"| skipExtension["Skip extension"]
    
    addExtension --> cythonize["cythonize(extensions)"]
    skipExtension --> cythonize
```

Sources: [setup.py:100-133](), [src/urh/dev/native/ExtensionHelper.py:130-240]()

### Compiler Detection and Feature Testing

The `ExtensionHelper` uses runtime compiler tests to detect library availability and features:

1. Creates a small test C program that calls the test function
2. Tries to compile and link against the device library
3. If successful, the device is considered available
4. Additional tests may be run to detect specific features

This approach ensures that URH only attempts to build extensions that will work on the current system.

Sources: [src/urh/dev/native/ExtensionHelper.py:59-94](), [src/urh/dev/native/ExtensionHelper.py:242-258]()

## Device Extension Interface

### Common Extension API Structure

Each device extension implements a common set of functions that are used by the corresponding device class:

```python
# Common functions in device extensions
get_device_list()       # List available devices
open(device_identifier) # Open a specific device
close()                 # Close the device
setup_stream()          # Setup a data stream
start_stream()          # Start streaming
stop_stream()           # Stop streaming
recv_stream()           # Receive data
send_stream()           # Send data
```

This consistent API allows the higher-level device classes to interact with the hardware in a uniform way.

Sources: [src/urh/dev/native/lib/limesdr.pyx:31-97](), [src/urh/dev/native/lib/limesdr.pyx:346-381]()

### Data Conversion Methods

A critical function of the native extensions is converting between the native data format used by the SDR hardware and the numpy arrays used within URH:

```python
# In Device classes
@staticmethod
def bytes_to_iq(buffer):
    """Convert bytes from device to IQ samples"""
    return np.frombuffer(buffer, dtype=np.float32).reshape((-1, 2), order="C")

@staticmethod
def iq_to_bytes(samples):
    """Convert IQ samples to bytes for device"""
    arr = Array("f", 2 * len(samples), lock=False)
    numpy_view = np.frombuffer(arr, dtype=np.float32)
    numpy_view[:] = samples.flatten(order="C")
    return arr
```

These methods handle the conversion between the binary data received from/sent to the device and the complex IQ samples used in signal processing.

Sources: [src/urh/dev/native/LimeSDR.py:173-181](), [src/urh/dev/native/AirSpy.py:72-73]()

## Device Class and Extension Integration

### Device Base Class

The `Device` base class provides a common interface for all SDR devices in URH. Device-specific implementations like `LimeSDR` and `AirSpy` inherit from this base class and use the corresponding native extensions.

```mermaid
classDiagram
    class Device {
        +DEVICE_LIB
        +DATA_TYPE
        +setup_device()
        +shutdown_device()
        +receive_sync()
        +send_sync()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class LimeSDR {
        +DEVICE_LIB = limesdr
        +DATA_TYPE = np.float32
        +setup_device()
        +shutdown_device()
        +receive_sync()
        +send_sync()
        +bytes_to_iq()
        +iq_to_bytes()
    }
    
    class AirSpy {
        +DEVICE_LIB = airspy
        +DATA_TYPE = np.float32
        +setup_device()
        +shutdown_device()
        +enter_async_receive_mode()
        +bytes_to_iq()
    }
    
    Device <|-- LimeSDR
    Device <|-- AirSpy
```

Sources: [src/urh/dev/native/LimeSDR.py:11-35](), [src/urh/dev/native/AirSpy.py:10-21]()

### Extension Usage in Device Classes

Device classes use their corresponding native extensions through the `DEVICE_LIB` attribute:

```python
class LimeSDR(Device):
    DEVICE_LIB = limesdr
    # ...

    @classmethod
    def setup_device(cls, ctrl_connection: Connection, device_identifier):
        ret = limesdr.open(device_identifier)
        # ...

    @classmethod
    def receive_sync(cls, data_conn: Connection):
        limesdr.recv_stream(data_conn, cls.SYNC_RX_CHUNK_SIZE, cls.LIME_TIMEOUT_RECEIVE_MS)
```

This approach allows for a clean separation between the device interface logic and the low-level hardware communication.

Sources: [src/urh/dev/native/LimeSDR.py:22-46](), [src/urh/dev/native/LimeSDR.py:112-115]()

## Extension Development Guide

### Creating a New Device Extension

To add support for a new SDR device:

1. Create a new entry in the `DEVICES` dictionary in `ExtensionHelper.py`:
   ```python
   "new_device": {
       "lib": "new_device_lib",
       "test_function": "new_device_function",
       "extras": {"FEATURE_SUPPORT": "feature_function"}
   }
   ```

2. Create the Cython extension files:
   - `new_device.pyx` with the implementation
   - `cnew_device.pxd` with the C function declarations

3. Create a device class that inherits from `Device` and uses the extension:
   ```python
   class NewDevice(Device):
       DEVICE_LIB = new_device
       # Implement required methods
   ```

Sources: [src/urh/dev/native/ExtensionHelper.py:22-56](), [src/urh/dev/native/LimeSDR.py:11-35]()

### Extension Testing and Debugging

When developing or debugging native extensions:

1. You can use the health check function to verify extension status:
   ```python
   from urh.dev.native.ExtensionHelper import perform_health_check
   status = perform_health_check()
   print(status)
   ```

2. Extensions can be built individually using:
   ```bash
   python -m src.urh.dev.native.ExtensionHelper -L /path/to/libs -I /path/to/includes
   ```

3. Look for generated C code and debugging information in the build directory

Sources: [src/urh/dev/native/ExtensionHelper.py:287-296](), [src/urh/dev/native/ExtensionHelper.py:299-340]()

## Platform-Specific Considerations

### Compiler Flags

URH uses different compiler flags depending on the platform:

| Platform | OpenMP Flag | NumPy Warning Flag |
|----------|-------------|-------------------|
| Windows  | `/openmp`   | None              |
| macOS    | None        | `-Wno-#warnings`  |
| Linux    | `-fopenmp`  | `-Wno-cpp`        |

macOS doesn't support OpenMP in the default compiler, which affects parallel processing in the extensions.

Sources: [setup.py:23-31]()

### Library Discovery

Library paths are searched in different locations depending on the platform:

- **Linux**: Standard library paths
- **macOS**: Additional checks in `/usr/local` and `/opt/homebrew`
- **Windows**: Looks in the current path and specified library directories

Source directories are adjusted for relative or absolute paths based on the platform requirements.

Sources: [src/urh/dev/native/ExtensionHelper.py:138-148](), [src/urh/dev/native/ExtensionHelper.py:271-275]()

## Common Issues and Solutions

### Missing Device Libraries

If a device library is not found during build:

1. Install the appropriate device library for your platform
2. Use the `-L` flag to specify additional library paths
3. Alternatively, use the `--with-device` flag to force building the extension

### Compilation Errors

Common reasons for compilation errors:

1. Incompatible library versions
2. Missing header files
3. Platform-specific issues

Solutions:
- Check if the required headers are installed
- Verify library compatibility
- Check compiler error messages for specific issues

### API Version Mismatch

Some device libraries (like BladeRF) check API version compatibility:

1. Set environment variables to specify the API version (e.g., `BLADERF_API_VERSION`)
2. The system can automatically detect the API version using test compilation
3. Version mismatch may require updating either URH or the device library

Sources: [src/urh/dev/native/ExtensionHelper.py:96-127](), [src/urh/dev/native/ExtensionHelper.py:202-232]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [data/pyinstaller_helper.py](data/pyinstaller_helper.py)
- [data/release.py](data/release.py)
- [data/requirements.txt](data/requirements.txt)
- [src/urh/ui/views/SimulatorMessageTableView.py](src/urh/ui/views/SimulatorMessageTableView.py)
- [src/urh/version.py](src/urh/version.py)
- [tests/test_simulator.py](tests/test_simulator.py)
- [tests/test_simulator_tab_gui.py](tests/test_simulator_tab_gui.py)
- [tests/utils_testing.py](tests/utils_testing.py)

</details>



This document outlines the standard release process for the Universal Radio Hacker (URH) project. It explains the versioning system, how releases are managed, and the steps involved in creating new releases. For information about building URH from source, see [Build System](#8.1).

## Versioning System

URH uses a semantic versioning scheme with three components in the format `MAJOR.MINOR.PATCH`. The version number is stored in [src/urh/version.py:1]() and is used throughout the application.

```python
VERSION = "2.9.8"
```

When a new release is created, the version number is automatically incremented according to the following rules:

- PATCH version is incremented for backward-compatible bug fixes and minor improvements
- MINOR version is incremented for new features that maintain backward compatibility
- MAJOR version is incremented for significant changes that may break backward compatibility

The release script automatically increments the PATCH version by default.

Sources: [src/urh/version.py](), [data/release.py:54-57]()

## Release Workflow

The diagram below illustrates the high-level release workflow used by the URH project:

```mermaid
flowchart TD
    A["Developer decides to create release"] --> B["Run release.py script"]
    B --> C["Check branch is master"]
    C --> D["Increment version in version.py"]
    D --> E["Commit version change"]
    E --> F["Push commit to GitHub"]
    F --> G["Create and push Git tag"]
    G --> H["Build and push Docker images"]
    
    subgraph "Optional/Separate Steps"
        I["Build platform-specific packages (PyInstaller)"]
        J["Create GitHub Release"]
    end
    
    G --> I
    G --> J
```

**Release Workflow Diagram**

Sources: [data/release.py:27-102]()

## Release Process Steps

### Prerequisites

Before starting the release process, ensure:

1. You are working on the `master` branch
2. All tests are passing
3. You have push access to the repository
4. Docker is installed (for Docker image creation)
5. You have DockerHub credentials (for pushing images)

### Step 1: Run the Release Script

The primary mechanism for creating a release is the `release.py` script located in the `data` directory. This script automates most of the release process:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "release.py"
    participant Git as "Git Repository"
    participant Docker as "DockerHub"
    
    Dev->>Script: Run release.py
    Script->>Script: Check current branch
    Script->>Script: Increment version number
    Script->>Git: Commit version change
    Script->>Git: Push commit
    Script->>Git: Create version tag
    Script->>Git: Push tag
    Script->>Docker: Build Docker image
    Script->>Docker: Push image to DockerHub
    Script->>Dev: Cleanup temporary files
```

**Release Script Execution Flow**

To run the release script:

```
python data/release.py
```

The script performs the following operations:

1. Verifies that you are on the `master` branch
2. Creates a temporary marker file to indicate a release is in progress
3. Reads the current version from `src/urh/version.py`
4. Increments the PATCH part of the version number
5. Updates the version file with the new version
6. Commits the version file change to Git with the message "version[new_version]"
7. Pushes the commit to GitHub
8. Creates a Git tag for the new version (e.g., "v2.9.9")
9. Pushes the tag to GitHub
10. Builds Docker images for the new version and "latest"
11. Pushes the Docker images to DockerHub
12. Cleans up temporary files

Sources: [data/release.py:27-102](), [src/urh/version.py]()

### Step 2: Building Platform-Specific Packages

After creating a new release tag, platform-specific packages can be built using PyInstaller. This process is facilitated by the `pyinstaller_helper.py` script:

```mermaid
flowchart TD
    A["Build Process Start"] --> B["Configure PyInstaller"]
    B --> C{"Platform Check"}
    C -->|"macOS"| D["Build single macOS app"]
    C -->|"Windows/Linux"| E["Build multiple executables"]
    E --> F["Build URH GUI app"]
    E --> G["Build URH Debug app"]
    E --> H["Build URH CLI app"]
    D --> I["Customize Info.plist"]
    F --> J["Copy CLI and Debug executables"]
    G --> J
    H --> J
    I --> K["Package complete"]
    J --> K
```

**Platform-Specific Build Process**

The `pyinstaller_helper.py` script handles:

- Including necessary hidden imports
- Adding data files to the package
- Setting appropriate icons based on platform
- Platform-specific customizations (e.g., Info.plist settings for macOS)
- Building both regular and debug versions on Windows/Linux

Sources: [data/pyinstaller_helper.py:22-109]()

## Docker Image Release

As part of the release process, Docker images are automatically built and published to DockerHub. These images provide an easy way to run URH without installing dependencies.

Two Docker image tags are created:
1. `jopohl/urh:latest` - Always points to the most recent release
2. `jopohl/urh:[version]` - Tagged with the specific version number

The Docker image build process is handled in the `release.py` script:

```python
call(["docker", "login"])
call(
    [
        "docker",
        "build",
        "--no-cache",
        "--tag",
        "jopohl/urh:latest",
        "--tag",
        "jopohl/urh:{}".format(cur_version),
        ".",
    ]
)
call(["docker", "push", "jopohl/urh:latest"])
call(["docker", "push", "jopohl/urh:{}".format(cur_version)])
```

Sources: [data/release.py:85-102]()

## Dependencies Management

The project's dependencies are specified in `requirements.txt`:

```
numpy<2.0.0
pyqt5
psutil
cython
setuptools
```

When preparing a release, ensure that all dependencies are properly specified and compatible with the new version.

Sources: [data/requirements.txt:1-5]()

## Post-Release Verification

After completing a release, it's recommended to:

1. Verify that the new version is correctly displayed in the GitHub repository
2. Check that the Docker images are available on DockerHub
3. Test the installation from PyPI (if applicable)
4. Download and test the platform-specific packages
5. Ensure the version displayed in the application matches the new version

## Release Automation Diagram

The diagram below shows how the different components of the release process interact:

```mermaid
graph TD
    subgraph "Version Management"
        A["version.py"] -->|"Contains"| B["VERSION variable"]
    end
    
    subgraph "Release Script"
        C["release.py"] -->|"Reads/Updates"| A
        C -->|"Creates"| D["Git Commit"]
        C -->|"Creates"| E["Git Tag"]
        C -->|"Builds"| F["Docker Images"]
    end
    
    subgraph "Distribution"
        G["pyinstaller_helper.py"] -->|"Builds"| H["Platform-specific packages"]
        F -->|"Push to"| I["DockerHub"]
    end
    
    E -->|"Triggers"| G
```

**Release Components Interaction**

Sources: [src/urh/version.py](), [data/release.py](), [data/pyinstaller_helper.py]()

## Conclusion

The URH release process is largely automated through scripts that handle version management, Git operations, and package building. This ensures consistency across releases and reduces the potential for human error. Following this documented process will help maintain a high-quality release cycle for the URH project.